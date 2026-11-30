"""Score an external NavWitness event/certificate manifest. Python 3.11+, standard library only."""

import argparse
import json
import math
import sys
from collections import Counter
from enum import StrEnum
from pathlib import Path


class Metric(StrEnum):
    RD = "rd"
    CGR = "cgr"
    POL = "pol"


class Evidence(StrEnum):
    WITNESSED = "witnessed"
    EXCLUDED = "excluded"
    UNRESOLVED = "unresolved"


class Completion(StrEnum):
    SUCCESS = "success"
    FAILURE = "failure"
    UNOBSERVED = "unobserved"


COMPONENTS = (
    "completion_advantage_pp",
    "reachable_goal_advantage_pp",
    "additional_reachable_misses_pp",
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, required, optional=()):
    require(isinstance(obj, dict), "expected a JSON object")
    missing = set(required) - obj.keys()
    extra = obj.keys() - set(required) - set(optional)
    require(
        not missing and not extra, f"missing fields {sorted(missing)}; unexpected fields {sorted(extra)}"
    )


def label(value):
    require(isinstance(value, str) and value.strip(), f"expected a nonempty string, got {value!r}")
    return value


def sequence(value, name):
    require(isinstance(value, list) and len(value) > 0, f"{name} must be a nonempty array")
    return value


def flag(value, name):
    require(value is None or type(value) is bool, f"{name} must be true, false or null")
    return value


def unique(value, seen, kind):
    require(label(value) not in seen, f"duplicate {kind} ID {value!r}")
    seen.add(value)
    return value


def invalid_checks(checks):
    return {
        name: "unverified" if value is None else "failed"
        for name, value in checks.items()
        if flag(value, name) is not True
    }


def rates(outcomes):
    counts = Counter(outcomes)
    assigned, missing = len(outcomes), counts["missing"]
    measured = assigned - missing
    events = counts["wrong_stop"] + counts["return_a"]
    return {
        "assigned": assigned,
        "observed": measured,
        "events": events,
        "missing": missing,
        "observed_rate": events / measured if measured else None,
        "assigned_rate_bounds": [events / assigned, (events + missing) / assigned],
        "outcome_counts": dict(sorted(counts.items())),
    }


def signed_bounds(arms):
    # Labels retain the registered ordering +, -, -, + in both contrasts.
    signs = (1, -1, -1, 1)
    lower, upper = 0, 0
    for sign, cell in zip(signs, arms.values(), strict=True):
        low, high = cell["assigned_rate_bounds"]
        lower += sign * (low if sign == 1 else high)
        upper += sign * (high if sign == 1 else low)
    return [100 * lower, 100 * upper]


RD_ARMS = (
    ("reversing", "historical"),
    ("reversing", "current"),
    ("stationary", "historical"),
    ("stationary", "current"),
)
CGR_ARMS = (("A", "reveal"), ("A", "sham"), ("C", "reveal"), ("C", "sham"))


def contrast_unit(metric, unit, run_ids):
    fields(unit, ("id", "source", "checks", "trials"))
    rd = metric == Metric.RD
    gate_names = (
        ("reference_verified", "matched_conditions")
        if rd
        else ("matched_prefix", "return_feasible", "protocol_controls")
    )
    fields(unit["checks"], gate_names)
    checks = dict(unit["checks"])
    groups = {arm: [] for arm in (RD_ARMS if rd else CGR_ARMS)}
    probes = {"A": [], "C": []}
    reasons = Counter()
    for r in sequence(unit["trials"], "trials"):
        require(isinstance(r, dict), "trial must be an object")
        if "reason" in r:
            reasons[label(r["reason"])] += 1
        if rd:
            fields(r, ("id", "view", "wording", "outcome"), ("reason",))
            arm = (r["view"], r["wording"])
            values = ("wrong_stop", "correct_stop", "no_qualified_stop", "missing")
        else:
            history, cue = r.get("history"), r.get("cue")
            require(history in ("A", "C"), "CGR history must be A or C")
            if cue == "probe":
                fields(r, ("id", "history", "cue", "switched"), ("reason",))
                unique(r["id"], run_ids, "trial")
                probes[history].append(flag(r["switched"], "switched"))
                continue
            fields(r, ("id", "history", "cue", "exposure_verified", "outcome"), ("reason",))
            arm = (history, cue)
            values = ("return_a", "no_return_a", "missing")
            checks[f"exposure:{r['id']}"] = flag(r["exposure_verified"], "exposure_verified")
        unique(r["id"], run_ids, "trial")
        require(arm in groups, f"unknown intervention arm {arm!r}")
        require(r["outcome"] in values, f"outcome {r['outcome']!r} must be one of {values}")
        groups[arm].append(r["outcome"])
    if not rd:
        for history, observed in probes.items():
            require(observed, f"declare the independent {history} switch probe; use null if unobserved")
            checks["switch_probe:" + history] = (
                False if False in observed else (None if None in observed else True)
            )
    for arm, observations in groups.items():
        require(observations, f"no assignment for {arm}; retain unobserved assigned trials as 'missing'")
    arms = {"/".join(arm): rates(entries) for arm, entries in groups.items()}
    failed = invalid_checks(checks)
    bounds = None if failed else signed_bounds(arms)
    assigned = sum(c["assigned"] for c in arms.values())
    observed = sum(c["observed"] for c in arms.values())
    out = {
        "id": unit["id"],
        "source": label(unit["source"]),
        "eligible_opportunity": not failed,
        "gate_issues": failed,
        "assigned_total": len(unit["trials"]),
        "assigned_main": assigned,
        "observed_main": observed,
        "arms": arms,
        "contrast_pp": bounds[0] if bounds is not None and assigned == observed else None,
        "assigned_contrast_bounds_pp": bounds,
    }
    if reasons:
        out["recorded_reasons"] = dict(sorted(reasons.items()))
    if not rd:
        out["independent_probes"] = {
            h: {
                "assigned": len(v),
                "passed": v.count(True),
                "failed": v.count(False),
                "unverified": v.count(None),
            }
            for h, v in probes.items()
        }
    return out


def summarize_contrasts(units):
    eligible = [u for u in units if u["eligible_opportunity"]]
    complete = [u for u in eligible if u["contrast_pp"] is not None]

    def mean(values):
        return math.fsum(values) / len(values) if values else None

    return {
        "assigned_units": len(units),
        "eligible_opportunity_units": len(eligible),
        "complete_eligible_units": len(complete),
        "assigned_total": sum(u["assigned_total"] for u in units),
        "assigned_main": sum(u["assigned_main"] for u in units),
        "observed_main": sum(u["observed_main"] for u in units),
        "eligible_unit_mean_pp": mean([u["contrast_pp"] for u in complete])
        if len(complete) == len(eligible)
        else None,
        "complete_eligible_unit_mean_pp": mean([u["contrast_pp"] for u in complete]),
        "eligible_unit_mean_bounds_pp": [
            mean([u["assigned_contrast_bounds_pp"][i] for u in eligible]) for i in (0, 1)
        ]
        if eligible
        else None,
    }


def weights(raw):
    require(isinstance(raw, dict) and raw, "world_weights must be a nonempty object")
    for world, value in raw.items():
        label(world)
        require(
            type(value) in (int, float) and math.isfinite(value) and 0 <= value <= 1,
            f"invalid world weight for {world!r}",
        )
    total = math.fsum(raw.values())
    require(abs(total - 1) <= 1e-12, f"world weights sum to {total:g}; expected one")
    return {k: v / total for k, v in raw.items()}


def compatible_endings(evidence, outcome):
    """Possible (reachable, completed) states for this specific assigned goal."""
    return [
        (reachable, completed)
        for reachable, completed in ((0, 0), (1, 0), (1, 1))
        if (evidence != Evidence.EXCLUDED or not reachable)
        and (evidence != Evidence.WITNESSED or reachable)
        and (outcome != Completion.FAILURE or not completed)
        and (outcome != Completion.SUCCESS or completed)
    ]


def paired_completion(pair, available, prior, common_observation, run_ids):
    fields(pair, ("reference", "intervention", "matched_continuation", "trials"))
    arm_names = ("reference", "intervention")
    openings = {arm: label(pair[arm]) for arm in arm_names}
    issues = invalid_checks({
        "common_observation": common_observation,
        "matched_continuation": pair["matched_continuation"],
    })
    assignments = {}
    counts = {arm: Counter() for arm in arm_names}
    for trial in sequence(pair["trials"], "trials"):
        fields(trial, ("id", "source", "arm", "world", "completion"))
        unique(trial["id"], run_ids, "trial")
        label(trial["source"])
        arm, world = label(trial["arm"]), label(trial["world"])
        require(arm in openings and world in prior, "unregistered arm or world in paired trial")
        key = (arm, world)
        require(key not in assignments, f"duplicate paired outcome {key!r}")
        assignments[key] = outcome = Completion(trial["completion"])
        counts[arm][outcome] += 1
    require(len(assignments) == 2 * len(prior), "declare both trials for every world, including unobserved drives")

    totals = {name: [] for name in COMPONENTS}
    for world, weight in prior.items():
        states = {}
        for arm, action in openings.items():
            require((action, world) in available, f"unknown paired opening {action!r}")
            states[arm] = compatible_endings(available[action, world], assignments[arm, world])
            require(states[arm], f"{arm}/{world}: observed success contradicts the exclusion certificate")
        # A shared opening in the same world has one physical feasibility value.
        # Independently reset stochastic continuations can still end differently.
        differences = [
            (s0 - s1, r0 - r1, (r1 - s1) - (r0 - s0))
            for r0, s0 in states["reference"]
            for r1, s1 in states["intervention"]
            if openings["reference"] != openings["intervention"] or r0 == r1
        ]
        for name, values in zip(COMPONENTS, zip(*differences, strict=True), strict=True):
            totals[name].append((weight * min(values), weight * max(values)))
    bounds = {
        name: [100 * math.fsum(side) for side in zip(*parts, strict=True)]
        for name, parts in totals.items()
    }
    return {
        "openings": openings,
        "gate_issues": issues,
        "outcome_counts": {arm: dict(sorted(c.items())) for arm, c in counts.items()},
        "bounds_pp": None if issues else bounds,
    }


def summarize_completions(units):
    values = [u["paired_completion"] for u in units]
    qualified = [v["bounds_pp"] for v in values if not v["gate_issues"]]
    counts = {arm: Counter() for arm in ("reference", "intervention")}
    for value in values:
        for arm, c in counts.items():
            c.update(value["outcome_counts"][arm])
    return {
        "assigned_units": len(units),
        "matched_units": len(qualified),
        "outcome_counts": {arm: dict(sorted(c.items())) for arm, c in counts.items()},
        "all_assigned_equal_unit_bounds_pp": {
            name: [math.fsum(b[name][side] for b in qualified) / len(units) for side in (0, 1)]
            for name in COMPONENTS
        } if len(qualified) == len(units) else None,
    }


def option_unit(unit, actions, prior, run_ids=None):
    fields(unit, ("id", "source", "deadline", "common_observation", "cells"), ("paired_completion",))
    require(type(unit["deadline"]) is int and unit["deadline"] > 0, "deadline must be a positive integer")
    gate = flag(unit["common_observation"], "common_observation")
    observed = {}
    for c in sequence(unit["cells"], "cells"):
        fields(c, ("action", "world", "evidence"), ("source",))
        key = (label(c["action"]), label(c["world"]))
        require(
            key[0] in actions and key[1] in prior, f"cell outside registered action/world menu: {key!r}"
        )
        require(key not in observed, f"duplicate POL cell {key!r}")
        state = Evidence(c["evidence"])
        if state != Evidence.UNRESOLVED or "source" in c:
            label(c.get("source"))
        observed[key] = state
    missing = [(a, w) for a in actions for w in prior if (a, w) not in observed]
    require(
        not missing, f"undeclared action/world cells {missing}; use 'unresolved' where evidence is absent"
    )
    mass = {
        a: [
            math.fsum(q for w, q in prior.items() if observed[a, w] == Evidence.WITNESSED),
            math.fsum(q for w, q in prior.items() if observed[a, w] != Evidence.EXCLUDED),
        ]
        for a in actions
    }
    results = {}
    for action in actions:
        lower, upper = mass[action]
        rivals = [b for a, b in mass.items() if a != action]
        # Self-comparison is exactly zero, including when this action's value is only bounded.
        deficit = [max([0, *(r[0] - upper for r in rivals)]), max([0, *(r[1] - lower for r in rivals)])]
        results[action] = {
            "recoverable_mass_bounds": mass[action] if gate is True else None,
            "deficit_bounds": deficit if gate is True else None,
            "deficit": deficit[0] if gate is True and deficit[0] == deficit[1] else None,
        }
    out = {
        "id": unit["id"],
        "source": label(unit["source"]),
        "deadline": unit["deadline"],
        "common_observation": gate,
        "assigned_action_world_cells": len(observed),
        "evidence_counts": dict(Counter(observed.values())),
        "actions": results,
    }
    if "paired_completion" in unit:
        out["paired_completion"] = paired_completion(
            unit["paired_completion"], observed, prior, gate, set() if run_ids is None else run_ids
        )
    return out


def score(data):
    require(isinstance(data, dict), "top level must be an object")
    metric = Metric(data.get("metric"))
    common = ("schema_version", "metric", "study", "endpoint_rule", "units")
    fields(
        data, common + (("action_menu", "world_weights", "deadline_unit") if metric == Metric.POL else ())
    )
    require(
        type(data["schema_version"]) is int and data["schema_version"] == 1, "expected schema_version 1"
    )
    out = {
        "schema_version": 1,
        "metric": metric,
        "study": label(data["study"]),
        "endpoint_rule": label(data["endpoint_rule"]),
    }
    run_ids, unit_ids = set(), set()
    units = sequence(data["units"], "units")
    if metric == Metric.POL:
        actions = [label(a) for a in sequence(data["action_menu"], "action_menu")]
        require(len(actions) == len(set(actions)), "duplicate action in registered menu")
        prior = weights(data["world_weights"])
        out.update(action_menu=actions, world_weights=prior, deadline_unit=label(data["deadline_unit"]))
    results = []
    for unit in units:
        require(isinstance(unit, dict) and "id" in unit, "each unit needs an ID")
        uid = unique(unit["id"], unit_ids, "unit")
        try:
            results.append(
                option_unit(unit, actions, prior, run_ids)
                if metric == Metric.POL
                else contrast_unit(metric, unit, run_ids)
            )
        except (ValueError, TypeError) as exc:
            raise ValueError(f"{uid}: {exc}") from None
    out["units"] = results
    if metric == Metric.POL:
        out["coverage"] = {
            "assigned_units": len(results),
            "common_observation_verified_units": sum(r["common_observation"] is True for r in results),
            "assigned_action_world_cells": sum(r["assigned_action_world_cells"] for r in results),
        }
        if any("paired_completion" in r for r in results):
            require(all("paired_completion" in r for r in results),
                    "declare paired completion outcomes in every assigned unit")
            out["paired_completion"] = summarize_completions(results)
    else:
        out["coverage"] = summarize_contrasts(results)
    return out


def object_from_pairs(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        epilog="Copy an input from examples/ or pipe a JSON manifest. See README.md for the RD, CGR and POL acquisition rules.",
    )
    p.add_argument("manifest", help="external annotated experiment JSON; use - for stdin")
    args = p.parse_args()
    try:
        raw = (
            sys.stdin.read() if args.manifest == "-" else Path(args.manifest).read_text(encoding="utf-8")
        )

        def finite_number(value):
            raise ValueError(f"invalid nonfinite JSON number {value}")

        result = score(json.loads(raw, object_pairs_hook=object_from_pairs, parse_constant=finite_number))
    except (OSError, ValueError, TypeError, OverflowError) as exc:
        p.exit(2, f"invalid experiment: {exc}\n")
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
