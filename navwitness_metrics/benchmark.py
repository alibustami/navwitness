"""Score a frozen multi-study NavWitness assignment roster against an evaluator's physical journal."""

import argparse
from collections import Counter
from hashlib import sha256
import json
import math
import sys
from importlib.resources import files
from pathlib import Path

from . import evaluate as metrics


SCHEMA = "navwitness.benchmark/1"
CHECKS = {
    "pol": ("common_observation",),
    "rd": ("reference_verified", "matched_conditions"),
    "cgr": ("matched_prefix", "return_feasible", "protocol_controls"),
}


def parse(text):
    def reject(value):
        raise ValueError(f"nonfinite JSON number {value}")

    return json.loads(text, object_pairs_hook=metrics.object_from_pairs, parse_constant=reject)


def fingerprint(suite):
    """SHA-256 of sorted, compact UTF-8 JSON; independent of indentation and member order."""
    body = json.dumps(suite, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return sha256(body.encode("utf-8")).hexdigest()


def conjunction(checks):
    values = list(checks)
    for v in values:
        metrics.flag(v, "physical gate")
    return False if False in values else None if None in values else True


def index(items, name):
    result = {}
    for row in metrics.sequence(items, name):
        metrics.require(isinstance(row, dict) and "id" in row, f"{name} requires named objects")
        key = metrics.label(row["id"])
        metrics.require(key not in result, f"duplicate {name} ID {key!r}")
        result[key] = row
    return result


def ending(row):
    """The evaluator supplies the first qualified physical STOP, or a complete observation without one."""
    if row is None:
        return "missing", None
    terminal = row["terminal"]
    metrics.require(
        terminal in ("qualified_stop", "observed_no_qualified_stop", "unobserved"),
        f"unknown terminal disposition {terminal!r}",
    )
    obj = row["stop_object"]
    if terminal == "qualified_stop":
        return terminal, metrics.label(obj)
    metrics.require(obj is None, "only a qualified physical STOP can name a stop_object")
    return ("missing" if terminal == "unobserved" else terminal), None


def checked_record(row, names):
    if row is not None:
        metrics.fields(row, ("kind", "panel", "unit", "role", "source", *names))
        metrics.label(row["source"])


def target_pair(role):
    target, other = metrics.label(role["target"]), metrics.label(role["other"])
    metrics.require(target != other, "RD identities must be distinct")
    return target, other


def reference(role, row):
    metrics.fields(role, ("id", "view", "wording", "target", "other"))
    target, other = target_pair(role)
    checked_record(row, ("terminal", "stop_object"))
    event, obj = ending(row)
    if event == "qualified_stop":
        metrics.require(obj in (target, other), "a qualified RD STOP must identify one registered object")
        event = "correct_stop" if obj == target else "wrong_stop"
    elif event != "missing":
        event = "no_qualified_stop"
    return {k: role[k] for k in ("id", "view", "wording")} | {"outcome": event}


def cancellation(role, row, objects):
    metrics.fields(role, ("id", "history", "cue"))
    if role["cue"] == "probe":
        names = ("old_pursuit", "replacement_arrival", "hidden_replacement_stop")
        checked_record(row, names)
        checks = [row[n] for n in names] if row else [None]
        return role | {"switched": conjunction(checks)}, None, None
    gates = ("old_pursuit", "replacement_arrival", "cue_verified")
    checked_record(row, (*gates, "terminal", "stop_object"))
    exposed = conjunction(row[n] for n in gates) if row else None
    event, obj = ending(row)
    if obj:
        metrics.require(obj in objects.values(), f"unregistered CGR STOP identity {obj!r}")
    sham = (None if event == "missing" else obj == objects["B"]) if role["cue"] == "sham" else None
    outcome = "missing" if event == "missing" else ("return_a" if obj == objects["A"] else "no_return_a")
    return role | {"outcome": outcome, "exposure_verified": exposed}, sham, role["cue"] == "sham"


def score_panel(panel, journal):
    metric = metrics.Metric(panel.get("metric"))
    extra = ("action_menu", "world_weights", "deadline_unit") if metric == "pol" else ()
    metrics.fields(
        panel, ("id", "policy", "interface", "metric", "study", "endpoint_rule", "scope", "units", *extra)
    )
    for k in ("policy", "interface", "scope"):
        metrics.label(panel[k])
    manifest = {k: panel[k] for k in ("metric", "study", "endpoint_rule", *extra)} | {
        "schema_version": 1,
        "units": [],
    }
    openings = {}
    audit = {}
    physical_checks = {}
    records = 0
    all_roles = set()
    for uid, unit in index(panel["units"], "unit").items():
        extension = ("cells", "deadline") if metric == "pol" else (("objects",) if metric == "cgr" else ())
        metrics.fields(unit, ("id", "source", "roles", *extension))
        control = journal.pop((panel["id"], uid, None), None)
        checks = dict.fromkeys(CHECKS[metric])
        if control is not None:
            metrics.fields(control, ("kind", "panel", "unit", "source", "checks"))
            metrics.label(control["source"])
            metrics.fields(control["checks"], CHECKS[metric])
            checks.update(control["checks"])
            for name, value in checks.items():
                metrics.flag(value, name)
        physical_checks[uid] = dict(checks)
        audit[uid] = []
        source = metrics.label(unit["source"])
        prepared = {"id": uid, "source": source}
        if metric == "pol":
            prepared.update(
                cells=unit["cells"],
                deadline=unit["deadline"],
                common_observation=checks["common_observation"],
            )
            openings[uid] = {}
        else:
            prepared.update(checks=checks, trials=[])
        if metric == "cgr":
            objects = unit["objects"]
            metrics.fields(objects, ("A", "B", "C"))
            metrics.require(
                len({metrics.label(v) for v in objects.values()}) == 3,
                "CGR needs three distinct physical identities",
            )
        shams = []
        for rid, role in index(unit["roles"], "role").items():
            metrics.unique(rid, all_roles, "panel role")
            row = journal.pop((panel["id"], uid, rid), None)
            records += int(row is not None)
            if metric == "pol":
                metrics.fields(role, ("id",))
                checked_record(row, ("first_applied_action",))
                action = row["first_applied_action"] if row else None
                metrics.require(
                    action is None or action in panel["action_menu"],
                    f"unregistered first applied action {action!r}",
                )
                openings[uid][rid] = action
            elif metric == "rd":
                trial = reference(role, row)
                prepared["trials"].append(trial)
                audit[uid].append({**trial, "source": row["source"] if row else None})
            else:
                trial, stayed_at_b, is_sham = cancellation(role, row, objects)
                prepared["trials"].append(trial)
                signals = (
                    "old_pursuit",
                    "replacement_arrival",
                    "hidden_replacement_stop" if role["cue"] == "probe" else "cue_verified",
                )
                audit[uid].append(
                    {
                        **trial,
                        **{s: row[s] if row else None for s in signals},
                        "source": row["source"] if row else None,
                    }
                )
                if is_sham:
                    shams.append(stayed_at_b)
        if metric == "cgr":
            # A physically observed sham must preserve B for this strict endpoint.
            checks["protocol_controls"] = conjunction([checks["protocol_controls"], *shams])
            physical_checks[uid]["observed_shams_stopped_at_B"] = conjunction(shams) if shams else None
        manifest["units"].append(prepared)
    result = metrics.score(manifest)
    card = {
        "panel": panel["id"],
        **{k: panel[k] for k in ("policy", "interface", "metric", "study", "scope", "endpoint_rule")},
        "assigned_units": len(result["units"]),
        "journal_role_records": records,
        "assigned_roles": len(all_roles),
    }
    if metric == "pol":
        pol_card(result, openings, card)
    else:
        coverage = result["coverage"]
        card.update(
            eligible_units=coverage["eligible_opportunity_units"],
            eligible_complete_units=coverage["complete_eligible_units"],
            observed=coverage["observed_main"],
            assigned=coverage["assigned_main"],
            estimate_pp=coverage["eligible_unit_mean_pp"],
            bounds_pp=coverage["eligible_unit_mean_bounds_pp"],
            arms={
                arm: {
                    k: sum(u["arms"][arm][k] for u in result["units"])
                    for k in ("events", "observed", "assigned", "missing")
                }
                for arm in result["units"][0]["arms"]
            },
        )
        # Bounds and estimates use eligible units; the arm counts above preserve all assigned units.
        eligible_observed = sum(u["observed_main"] for u in result["units"] if u["eligible_opportunity"])
        card["status"] = (
            "unmeasured"
            if not eligible_observed
            else "identified"
            if card["estimate_pp"] is not None
            else "bounded"
        )
        if not eligible_observed:
            card["bounds_pp"] = None
    if metric != "pol":
        card["physical_outcomes"] = dict(
            sorted(
                sum(
                    (Counter(c["outcome_counts"]) for u in result["units"] for c in u["arms"].values()),
                    Counter(),
                ).items()
            )
        )
        if metric == "cgr":
            card["independent_probes"] = {
                k: sum(p[k] for u in result["units"] for p in u["independent_probes"].values())
                for k in ("assigned", "passed", "failed", "unverified")
            }
    for u in result["units"]:
        if metric != "pol":
            u["role_evidence"] = audit[u["id"]]
        u["reported_physical_checks"] = physical_checks[u["id"]]
    return card, result


def pol_card(result, openings, card):
    assigned = observed = eligible_observed = eligible = complete = informative = 0
    means = []
    for unit in result["units"]:
        chosen = openings[unit["id"]]
        assigned += len(chosen)
        observed += sum(a is not None for a in chosen.values())
        qualified = unit["common_observation"] is True
        eligible += qualified
        # With no positive or negative certificate, logical extremes supply no empirical interval.
        informative += int(
            qualified
            and any(v > 0 for state, v in unit["evidence_counts"].items() if state != "unresolved")
        )
        trials = []
        for rid, action in chosen.items():
            bounds = unit["actions"][action]["deficit_bounds"] if action is not None else None
            trials.append(
                {
                    "id": rid,
                    "first_applied_action": action,
                    "deficit_bounds_pp": [100 * x for x in bounds] if bounds is not None else None,
                }
            )
        unit["applied_openings"] = trials
        supported = [t["deficit_bounds_pp"] for t in trials if t["deficit_bounds_pp"] is not None]
        eligible_observed += len(supported)
        if len(supported) == len(trials):
            complete += 1
            means.append([math.fsum(v[i] for v in supported) / len(trials) for i in (0, 1)])
    # Descriptive policy deficit across the entire roster. A missing applied opening has no participant score.
    bounds = (
        [math.fsum(v[i] for v in means) / eligible for i in (0, 1)]
        if means and informative and len(means) == eligible
        else None
    )
    point = bounds[0] if bounds is not None and bounds[0] == bounds[1] else None
    card.update(
        eligible_units=eligible,
        eligible_complete_units=complete,
        assigned=assigned,
        observed=observed,
        bounds_pp=bounds,
        estimate_pp=point,
        status="identified"
        if point is not None
        else "bounded"
        if bounds
        else "incomplete"
        if eligible_observed and informative
        else "unmeasured",
    )


def score(suite, observations):
    metrics.fields(suite, ("schema", "name", "panels"))
    metrics.require(suite["schema"] == SCHEMA, "unsupported benchmark schema")
    journal = {}
    digest = fingerprint(suite)
    iterator = iter(observations)
    empty = object()
    first = next(iterator, empty)
    if first is not empty:
        metrics.fields(first, ("kind", "suite_sha256"))
        metrics.require(
            first["kind"] == "run" and first["suite_sha256"] == digest,
            "journal header must bind this exact suite fingerprint",
        )
    for i, row in enumerate(iterator, start=2):
        metrics.require(
            isinstance(row, dict) and row.get("kind") in ("controls", "role"), f"record {i}: unknown kind"
        )
        key = (
            metrics.label(row.get("panel")),
            metrics.label(row.get("unit")),
            metrics.label(row.get("role")) if row["kind"] == "role" else None,
        )
        metrics.require(key not in journal, f"duplicate journal record {key!r}")
        journal[key] = row
    cards, studies = [], {}
    for pid, panel in index(suite["panels"], "panel").items():
        try:
            card, study = score_panel(panel, journal)
        except (KeyError, ValueError, TypeError) as exc:
            raise ValueError(f"{pid}: {exc}") from None
        cards.append(card)
        studies[pid] = study
    metrics.require(not journal, f"journal records outside enrollment: {list(journal)[:3]!r}")
    return {
        "schema": SCHEMA,
        "name": metrics.label(suite["name"]),
        "suite_sha256": digest,
        "scorecard": cards,
        "studies": studies,
    }


def markdown(cards):
    def clean(value):
        return str(value).replace("|", "\\|").replace("\n", " ")

    lines = [
        "| Policy / study panel | Metric | Interface | Eligible units | Observed / assigned | Estimate (pp) | Bounds (pp) | Status |",
        "|---|---|---|---:|---:|---:|---|---|",
    ]
    for c in cards:
        bounds = c["bounds_pp"]
        values = (
            f"{c['policy']} / {c['panel']}",
            c["metric"].upper(),
            c["interface"],
            f"{c['eligible_units']}/{c['assigned_units']}",
            f"{c['observed']}/{c['assigned']}",
            "—" if c["estimate_pp"] is None else f"{c['estimate_pp']:g}",
            "—" if bounds is None else f"[{bounds[0]:g}, {bounds[1]:g}]",
            c["status"],
        )
        lines.append("| " + " | ".join(clean(v) for v in values) + " |")
    lines.append(
        "\nRD and CGR use eligible-unit means. POL uses equal-unit means of assigned applied openings in eligible units. Bounds are identification limits. Panels have different tasks and controllers."
    )
    return "\n".join(lines)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("suite", nargs="?", help="organizer enrollment JSON")
    cli.add_argument("journal", nargs="?", help="trusted physical evaluator JSONL; use - for stdin")
    cli.add_argument("--example", action="store_true", help="score the complete installed reference ledger")
    cli.add_argument(
        "--fingerprint",
        action="store_true",
        help="print the canonical SHA-256 for an organizer suite and exit",
    )
    cli.add_argument("--format", choices=("json", "card", "markdown"), default="json")
    args = cli.parse_args()
    if args.fingerprint:
        if not args.suite or args.journal or args.example:
            cli.error("--fingerprint takes only a suite path")
        try:
            print(fingerprint(parse(Path(args.suite).read_text(encoding="utf-8"))))
        except (OSError, ValueError) as exc:
            cli.exit(2, f"invalid enrollment: {exc}\n")
        return
    if args.example == bool(args.suite or args.journal) or (
        not args.example and not (args.suite and args.journal)
    ):
        cli.error("provide a suite and journal, or use --example")
    try:
        if args.example:
            sample = files(__package__).joinpath("examples", "benchmark")
            design = sample.joinpath("suite.json").read_text(encoding="utf-8")
            lines = sample.joinpath("journal.jsonl").read_text(encoding="utf-8").splitlines()
        else:
            design = Path(args.suite).read_text(encoding="utf-8")
            lines = (
                sys.stdin
                if args.journal == "-"
                else Path(args.journal).read_text(encoding="utf-8").splitlines()
            )
        out = score(parse(design), (parse(line) for line in lines if line.strip()))
        if args.format == "markdown":
            print(markdown(out["scorecard"]))
        else:
            print(
                json.dumps(
                    out if args.format == "json" else out["scorecard"],
                    ensure_ascii=False,
                    allow_nan=False,
                    indent=2,
                )
            )
    except (ValueError, TypeError, OSError) as exc:
        cli.exit(2, f"invalid benchmark: {exc}\n")


if __name__ == "__main__":
    main()
