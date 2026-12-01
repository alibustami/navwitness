"""Regrade the seven-building endpoint comparisons using the public CSV alone (Python standard library)."""

import argparse
import csv
import json
from collections import Counter
from itertools import product
from pathlib import Path

RADII = (200, 250, 300, 325)
BANDS = ("below_2", "2_to_2.5", "2.5_to_3", "3_to_3.25", "3.25_or_more")
KINDS = ("different_destination", "same_destination", "canonical_destinations")
TERMS = "https://kaldir.vc.cit.tum.de/matterport/MP_TOS.pdf"
FIELDS = [
    "building",
    "direction",
    "contrast",
    "human_version",
    "radius_cm",
    "opening_match",
    "first_end",
    "second_end",
    "first_range_m",
    "second_range_m",
    "first_success",
    "second_success",
    "paired_change",
    "different_next_action",
    "different_action_sequence",
    "source_terms",
]


def verify(file):
    with file.open(newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDS:
            raise ValueError("Unexpected public data fields")
        rows = list(reader)
    assigned = {
        (h, d, k, v, r)
        for h, d, k, r in product("ABCDEFG", (1, 2), KINDS, RADII)
        for v in ((0,) if k == KINDS[2] else (1, 2))
    }
    seen = set()
    frequencies = {}
    conditions = {}
    for row in rows:
        h, d, k, v, r = (
            row["building"],
            int(row["direction"]),
            row["contrast"],
            int(row["human_version"]),
            int(row["radius_cm"]),
        )
        key = h, d, k, v, r
        if key not in assigned or key in seen or row["source_terms"] != TERMS:
            raise ValueError("Invalid assignment, duplication or missing terms")
        seen.add(key)
        matched = row["opening_match"]
        if matched not in ("0", "1"):
            raise ValueError("Invalid opening qualification")
        both = []
        for name in ("first", "second"):
            terminal = row[name + "_end"]
            band = BANDS.index(row[name + "_range_m"])
            if terminal not in ("cap", "stop"):
                raise ValueError("Unrecognized physical termination")
            hit = int(terminal == "stop" and band <= RADII.index(r))
            if int(row[name + "_success"]) != hit:
                raise ValueError("STOP flag conflicts with the recorded distance interval")
            both.append(hit)
        diffs = [row[c] for c in ("different_next_action", "different_action_sequence")]
        if matched == "1":
            change = both[1] - both[0]
            if row["paired_change"] != str(change) or any(j not in ("0", "1") for j in diffs):
                raise ValueError("Qualified pair lost an observation")
            result = ("neither", "second_only", "first_only", "both")[2 * both[0] + both[1]]
        else:
            if row["paired_change"] or any(diffs):
                raise ValueError("Unresolved pair received a numerical estimate")
            result = "unresolved"
        count = frequencies.setdefault((k, r), Counter())
        count[result] += 1
        # Phrase versions share the very same unchanged course, once per house and direction.
        if k == "same_destination":
            old = conditions.setdefault((h, d, r), both[0])
            if old != both[0]:
                raise ValueError("Repeated unchanged control differs")
    if seen != assigned:
        raise ValueError("Incomplete seven-building design")
    out = {}
    for (k, r), counts in sorted(frequencies.items()):
        net = counts["second_only"] - counts["first_only"]
        unknown = counts["unresolved"]
        out[f"{k}/{r}"] = {
            "assigned": sum(counts.values()),
            "matched": sum(counts.values()) - unknown,
            "second_only": counts["second_only"],
            "first_only": counts["first_only"],
            "both": counts["both"],
            "neither": counts["neither"],
            "unresolved": unknown,
            "net_bounds": [net - unknown, net + unknown],
        }
    return {
        "rows": len(rows),
        "primary_pairs": 28,
        "primary_radius_cm": 300,
        "by_contrast_and_radius": out,
        "unchanged_old_goal_success_at_3m": sum(n for (*_, r), n in conditions.items() if r == 300),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "csv", nargs="?", type=Path, default=Path(__file__).with_name("r2r-wording-comparisons.csv")
    )
    print(json.dumps(verify(p.parse_args().csv), indent=2, sort_keys=True))
