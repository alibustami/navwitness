"""Turn registered openings and qualified native STOPs into a conservative POL manifest."""

import argparse
import json
from pathlib import Path
import sys

from .evaluate import fields, label, object_from_pairs, score, sequence


def witness_manifest(registration, observations):
    """Keep the earliest in-budget witness per registered cell. All other cells remain open."""
    fields(
        registration,
        (
            "schema_version",
            "metric",
            "study",
            "endpoint_rule",
            "deadline_unit",
            "action_menu",
            "world_weights",
            "units",
        ),
    )
    if registration["metric"] != "pol":
        raise ValueError("This adapter needs a POL registration.")
    actions = sequence(registration["action_menu"], "action_menu")
    worlds = registration["world_weights"]
    if not isinstance(worlds, dict):
        raise ValueError("world_weights must map goal IDs to their probabilities.")
    units = []
    cells = {}
    deadlines = {}
    for unit in sequence(registration["units"], "units"):
        fields(unit, ("id", "source", "common_observation", "deadline"))
        unit_id = label(unit["id"])
        deadlines[unit_id] = unit["deadline"]
        unit_cells = []
        for action in actions:
            for world in worlds:
                cell = {"action": label(action), "world": world, "evidence": "unresolved"}
                cells[unit_id, action, world] = cell
                unit_cells.append(cell)
        units.append({**unit, "cells": unit_cells})
    manifest = {**registration, "units": units}
    score(manifest)  # Reuse the released schema and numeric checks before reading a journal.

    witnesses = {}
    for row in observations:
        fields(row, ("unit", "action", "world", "qualified_stop_at", "source"))
        key = tuple(label(row[k]) for k in ("unit", "action", "world"))
        if key not in cells:
            raise ValueError(f"Unregistered unit, opening or goal: {key!r}")
        source = label(row["source"])
        stop = row["qualified_stop_at"]
        if stop is None:
            continue
        if type(stop) is not int or stop < 1:
            raise ValueError(
                "qualified_stop_at must be a positive integer in deadline units or null."
            )
        if stop <= deadlines[key[0]]:
            witness = (stop, source)
            if key not in witnesses or witness < witnesses[key]:
                witnesses[key] = witness
    for key, (_, source) in witnesses.items():
        cells[key].update(evidence="witnessed", source=source)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "registration", type=Path, help="Fixed POL design JSON, with unit metadata and no cells"
    )
    parser.add_argument(
        "observations", help="One native STOP observation per JSON line, or - for stdin"
    )
    args = parser.parse_args()

    def decode(line):
        return json.loads(line, object_pairs_hook=object_from_pairs)

    def convert(stream):
        return witness_manifest(design, (decode(line) for line in stream if line.strip()))

    try:
        design = decode(args.registration.read_text(encoding="utf-8"))
        if args.observations == "-":
            manifest = convert(sys.stdin)
        else:
            with open(args.observations, encoding="utf-8") as stream:
                manifest = convert(stream)
        print(json.dumps(manifest, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, OverflowError) as error:
        parser.exit(2, f"invalid rollout evidence: {error}\n")


if __name__ == "__main__":
    main()
