"""Count physically verified opposite turn pairs in one native navigation journal."""

from __future__ import annotations

import argparse
from collections import Counter, deque
from collections.abc import Iterable, Iterator, Mapping
from contextlib import nullcontext
from dataclasses import dataclass
from enum import IntEnum
import gzip
import json
import math
from pathlib import Path
import re
import sys


class Action(IntEnum):
    STOP = 0
    FORWARD = 1
    LEFT = 2
    RIGHT = 3


_REQUIRED = {"step", "action", "position", "rotation_xyzw", "collision", "geodesic_m"}
_RGB_DIGEST = re.compile(r"[0-9a-f]{64}")
_OPPOSITES = {(Action.LEFT, Action.RIGHT), (Action.RIGHT, Action.LEFT)}


def _vector(row: Mapping, key: str, length: int) -> tuple:
    values = row[key]
    if (
        not isinstance(values, (list, tuple))
        or len(values) != length
        or not all(type(v) in (int, float) and math.isfinite(v) for v in values)
    ):
        raise ValueError(f"{key} needs {length} finite numeric coordinates")
    return tuple(values)


@dataclass(frozen=True, slots=True)
class _State:
    step: int
    action: Action | None
    position: tuple
    rotation: tuple
    collision: bool
    distance: float
    rgb: str | None

    @classmethod
    def from_row(cls, row: Mapping, step: int) -> _State:
        if not isinstance(row, Mapping) or not _REQUIRED.issubset(row):
            raise ValueError("expected a native state with " + ", ".join(sorted(_REQUIRED)))
        if type(row["step"]) is not int or row["step"] != step:
            raise ValueError(f"expected contiguous native step {step}")
        action = row["action"]
        if step == 0:
            if action is not None:
                raise ValueError("reset action must be null")
        else:
            if type(action) is not int:
                raise ValueError("action must be an issued command 0, 1, 2 or 3")
            action = Action(action)
        if type(row["collision"]) is not bool:
            raise ValueError("collision must be true or false")
        position = _vector(row, "position", 3)
        rotation = _vector(row, "rotation_xyzw", 4)
        if not 0.99 < math.hypot(*rotation) < 1.01:
            raise ValueError("rotation_xyzw must be a near-unit quaternion")
        distance = row["geodesic_m"]
        if distance == "inf":  # Native capture encodes an unreachable goal with this string.
            distance = math.inf
        elif type(distance) not in (int, float) or not math.isfinite(distance) or distance < 0:
            raise ValueError('geodesic_m needs a finite nonnegative distance or "inf"')
        rgb = row.get("rgb_sha256")
        if rgb is not None and (not isinstance(rgb, str) or not _RGB_DIGEST.fullmatch(rgb)):
            raise ValueError("rgb_sha256 must be a lowercase SHA-256 digest or null")
        return cls(step, action, position, rotation, row["collision"], distance, rgb)


def _rotation_deg(a: tuple, b: tuple) -> float:
    # Same shortest 3-D rotation and product-of-norms guard as the registered census.
    norm = math.sqrt(sum(x * x for x in a) * sum(x * x for x in b))
    if not 0.99 < norm < 1.01:
        raise ValueError("nonunit native quaternion pair")
    dot = abs(sum(x * y for x, y in zip(a, b)))
    return math.degrees(2 * math.acos(min(1.0, dot / norm)))


def count_inverse_turns(rows: Iterable[Mapping]) -> dict:
    """Score one reset-first stream of post-action states. Return JSON-compatible counts and steps."""
    window: deque[_State] = deque(maxlen=3)
    failed: Counter[str] = Counter()
    candidates = eligible = compared = same = 0
    events = []
    for step, row in enumerate(rows):
        if window and window[-1].action == Action.STOP:
            raise ValueError(f"step {step}: another state follows an issued STOP")
        try:
            state = _State.from_row(row, step)
        except (ValueError, OverflowError) as exc:
            raise ValueError(f"step {step}: {exc}") from exc
        window.append(state)
        if len(window) < 3:
            continue
        before, middle, end = window
        if (middle.action, end.action) not in _OPPOSITES:
            continue
        candidates += 1
        first_deg = _rotation_deg(before.rotation, middle.rotation)
        second_deg = _rotation_deg(middle.rotation, end.rotation)
        checks = {
            "noncollision": not (middle.collision or end.collision),
            "stationary": before.position == middle.position == end.position,
            "turn_magnitude": abs(first_deg - 30) <= 0.01 and abs(second_deg - 30) <= 0.01,
            "heading_restored": _rotation_deg(before.rotation, end.rotation) <= 0.01,
            "same_goal_distance": before.distance == middle.distance == end.distance,
        }
        if not all(checks.values()):
            failed.update(k for k, passed in checks.items() if not passed)
            continue
        eligible += 1
        if events and middle.step == events[-1]["second_step"]:
            continue
        same_rgb = None
        if before.rgb is not None and end.rgb is not None:
            same_rgb = before.rgb == end.rgb
            compared += 1
            same += same_rgb
        events.append(
            {
                "first_step": middle.step,
                "second_step": end.step,
                "first_action": middle.action.name,
                "same_return_rgb": same_rgb,
                "finite_goal_distance": math.isfinite(before.distance),
            }
        )
    if not window or window[-1].step == 0:
        raise ValueError("a journal requires a reset and at least one issued action")
    return {
        "issued_actions": window[-1].step,
        "opposite_candidates": candidates,
        "eligible_overlaps_allowed": eligible,
        "pairs": len(events),
        "failed_checks": dict(sorted(failed.items())),
        "return_rgb_compared": compared,
        "same_return_rgb": same,
        "events": events,
    }


def _unique_keys(pairs: list[tuple]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ValueError(f"nonfinite JSON number {value}")


def _journal(lines: Iterable[str]) -> Iterator[Mapping]:
    for number, line in enumerate(lines, 1):
        try:
            yield json.loads(line, object_pairs_hook=_unique_keys, parse_constant=_reject_constant)
        except ValueError as exc:
            raise ValueError(f"line {number}: {exc}") from exc


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "journal", help="native steps.jsonl, steps.jsonl.gz, or - for plaintext stdin"
    )
    args = parser.parse_args()
    try:
        if args.journal == "-":
            source = nullcontext(sys.stdin)
        else:
            path = Path(args.journal)
            source = (
                gzip.open(path, "rt", encoding="utf-8")
                if path.suffix == ".gz"
                else path.open(encoding="utf-8")
            )
        with source as lines:
            result = count_inverse_turns(_journal(lines))
    except (OSError, EOFError, ValueError) as exc:
        parser.exit(2, f"invalid journal: {exc}\n")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
