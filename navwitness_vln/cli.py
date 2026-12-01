"""Attach auditable NavWitness results to existing VLN predictions without rerunning models."""

import argparse
import hashlib
import json
import math
from importlib.resources import files
from pathlib import Path
from tempfile import TemporaryDirectory

from navwitness_metrics.benchmark import fingerprint, parse, score
from .observations import reconstruct

METRICS = ("pol", "rd", "cgr")


def digest(value):
    return hashlib.sha256(
        json.dumps(
            value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        ).encode()
    ).hexdigest()


def position(value):
    return (
        isinstance(value, list)
        and len(value) == 3
        and all(type(v) in (int, float) and math.isfinite(v) for v in value)
    )


def read_prediction(kind, content, episode):
    """Select an original row; the data producer's official evaluator owns all ordinary scores."""
    if kind == "r2r":
        row = parse(content)[episode]
        if (
            not isinstance(row, list)
            or not row
            or any(
                not isinstance(s, dict) or not {"position", "heading", "stop"} <= s.keys()
                for s in row
            )
        ):
            raise ValueError("R2R-CE needs its original per-episode sequence of states")
        if any(
            not position(s["position"])
            or type(s["stop"]) is not bool
            or type(s["heading"]) not in (int, float)
            or not math.isfinite(s["heading"])
            for s in row
        ):
            raise ValueError("Invalid original R2R-CE position, heading, or STOP flag")
        return row, len(row)
    selected = [
        r
        for line in content.splitlines()
        if line.strip() and str((r := parse(line))["instruction_id"]) == episode
    ]
    if (
        len(selected) != 1
        or not isinstance(selected[0].get("path"), list)
        or not selected[0]["path"]
    ):
        raise ValueError(
            "Expected exactly one nonempty English RxR-CE path for this instruction ID"
        )
    if not all(position(p) for p in selected[0]["path"]):
        raise ValueError("An original English RxR-CE path needs finite three-dimensional positions")
    return selected[0], len(selected[0]["path"])


def read_cards(design, lines):
    records = [parse(line) for line in lines.splitlines() if line.strip()]
    return score(design, records)["scorecard"], records


def ordinary(kind, content, episode, metrics=None, supplements=None):
    row, count = read_prediction(kind, content, episode)
    identity = digest(row)
    result = {
        "format": kind,
        "episode": episode,
        "prediction_record_sha256": identity,
        "reported_states": count,
        "official_metrics": None,
        "diagnostics": {
            m: {
                "status": "unmeasured",
                "estimate_pp": None,
                "assigned_units": None,
                "reason": "no linked registered intervention",
            }
            for m in METRICS
        },
        "scope": "Ordinary scores describe the selected episode. A linked diagnostic summarizes its separately enrolled panel.",
    }
    if metrics is not None:
        official = metrics[episode]
        if not isinstance(official, dict):
            raise ValueError("Expected an episode-keyed organizer metrics object")
        result["official_metrics"] = official
    if supplements is None:
        return result
    design, journal, bindings = supplements
    cards, records = read_cards(design, journal)
    if not isinstance(bindings, list) or not bindings:
        raise ValueError("Expected at least one evaluator-issued enrollment link")
    if len({(b["policy"], b["interface"]) for b in bindings}) != 1:
        raise ValueError(
            "A prediction cannot link diagnostic panels from different actors or interfaces"
        )
    seen = set()
    for b in bindings:
        if (b["format"], str(b["episode"]), b["prediction_record_sha256"], b["suite_sha256"]) != (
            kind,
            episode,
            identity,
            fingerprint(design),
        ):
            raise ValueError("Different episode, prediction or enrollment fingerprint")
        (card,) = [c for c in cards if c["panel"] == b["panel"]]
        if (card["policy"], card["interface"]) != (b["policy"], b["interface"]):
            raise ValueError("Policy or controller interface differs from enrolled panel")
        matched = [
            r
            for r in records
            if r.get("kind") == "role"
            and (r["panel"], r["unit"], r["role"], r["source"])
            == (b["panel"], b["unit"], b["role"], b["source"])
        ]
        if len(matched) != 1:
            raise ValueError("No corresponding recorded role and physical trace")
        metric = card["metric"]
        if metric in seen:
            raise ValueError("Ambiguous diagnostic panels for this episode; score both separately")
        seen.add(metric)
        result["diagnostics"][metric] = card
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command")
    example = sub.add_parser(
        "examples", help="export rights-cleared inputs to a new directory for reuse"
    )
    example.add_argument("destination", type=Path)
    demo = sub.add_parser(
        "demo", help="score three recorded control experiments and an ordinary trajectory"
    )
    demo.add_argument(
        "--table", action="store_true", help="show a compact human-readable scorecard"
    )
    panels = sub.add_parser(
        "panels", help="score an entire registered suite and physical evaluator journal"
    )
    panels.add_argument("suite", type=Path)
    panels.add_argument("journal", type=Path)
    episode = sub.add_parser(
        "episode", help="keep an existing prediction and its original organizer metrics"
    )
    episode.add_argument("format", choices=("r2r", "rxr"))
    episode.add_argument("predictions", type=Path)
    episode.add_argument("episode")
    episode.add_argument(
        "--metrics", type=Path, help="organizer metrics JSON keyed by episode/instruction ID"
    )
    for key in ("suite", "journal", "binding"):
        episode.add_argument("--" + key, type=Path)
    a = parser.parse_args(argv)
    try:
        if a.command in (None, "demo"):
            d = files("navwitness_vln.fixtures")
            s = parse(d.joinpath("suite.json").read_text())
            j = d.joinpath("journal.jsonl").read_text()
            with TemporaryDirectory() as scratch:
                observed = reconstruct(
                    s,
                    j,
                    parse(d.joinpath("native-motors.json").read_text()),
                    parse(d.joinpath("cgr-observations.json").read_text()),
                    Path(scratch) / "roles.jsonl",
                )
            out = {
                "ordinary_submission": ordinary("r2r", d.joinpath("r2r.json").read_text(), "1"),
                "independent_control_panels": read_cards(s, observed)[0],
                "source_notes": parse(d.joinpath("notes.json").read_text()),
            }
            if getattr(a, "table", False):
                print(
                    "Ordinary prediction (without linked interventions): POL unknown | RD unknown | CGR unknown"
                )
                print(
                    "Panel | Policy | Metric | Eligible/assigned units | Observed/assigned roles | Estimate (pp)"
                )
                for card in out["independent_control_panels"]:
                    estimate = card["estimate_pp"]
                    print(
                        f"{card['panel']} | {card['policy']} | {card['metric'].upper()} | "
                        f"{card['eligible_units']}/{card['assigned_units']} | {card['observed']}/{card['assigned']} | "
                        + ("unknown" if estimate is None else f"{estimate:g}")
                    )
                return
        elif a.command == "examples":
            a.destination.mkdir(parents=True, exist_ok=False)
            examples = files("navwitness_vln.fixtures")
            written = []
            for name in (
                "suite.json",
                "journal.jsonl",
                "r2r.json",
                "rxr.jsonl",
                "r2r-binding.json",
                "rxr-binding.json",
                "cgr-observations.json",
                "native-motors.json",
                "notes.json",
                "CC-BY-4.0.txt",
                "evidence.json",
            ):
                (a.destination / name).write_bytes(examples.joinpath(name).read_bytes())
                written.append(name)
            out = {"files": written}
        elif a.command == "panels":
            out = read_cards(parse(a.suite.read_text()), a.journal.read_text())[0]
        else:
            flags = (a.suite, a.journal, a.binding)
            if any(flags) and not all(flags):
                raise ValueError("Provide --suite, --journal and --binding together")
            supplements = (
                (parse(a.suite.read_text()), a.journal.read_text(), parse(a.binding.read_text()))
                if all(flags)
                else None
            )
            out = ordinary(
                a.format,
                a.predictions.read_text(),
                a.episode,
                parse(a.metrics.read_text()) if a.metrics else None,
                supplements,
            )
        print(json.dumps(out, ensure_ascii=False, allow_nan=False, indent=2))
    except (OSError, KeyError, ValueError, TypeError) as exc:
        parser.exit(2, "invalid evidence: " + str(exc) + "\n")
