"""Build a uniform future-goal roster from publisher VLN-CE annotations before scoring actions."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
from typing import Any, Iterable


@dataclass(frozen=True, order=True)
class Start:
    scene: str
    position: tuple[float, ...]
    rotation: tuple[float, ...]


@dataclass(frozen=True)
class EnrollmentRule:
    min_goals: int = 3
    outside_radius_m: float = 3.001
    language: str | None = None

    def __post_init__(self) -> None:
        if (
            type(self.min_goals) is not int
            or self.min_goals < 2
            or type(self.outside_radius_m) not in (int, float)
            or not math.isfinite(self.outside_radius_m)
            or self.outside_radius_m < 0
        ):
            raise ValueError(
                "Require at least two goals and a finite nonnegative exclusion radius."
            )
        if self.language is not None and (
            not isinstance(self.language, str) or not self.language.strip()
        ):
            raise ValueError("Language must be a nonempty BCP-47 prefix.")


def vector(value: object, dim: int, label: str) -> tuple[float, ...]:
    if not isinstance(value, (list, tuple)) or len(value) != dim:
        raise ValueError(f"{label} must have {dim} coordinates.")
    if any(
        isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x)
        for x in value
    ):
        raise ValueError(f"{label} contains a non-finite or non-numeric coordinate.")
    return tuple(float(x) if x else 0.0 for x in value)


def identifier(value: object, label: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)) or not str(value).strip():
        raise ValueError(f"{label} must be an integer or nonempty string.")
    return str(value)


def start_pose(episode: dict) -> Start:
    scene = episode["scene_id"]
    if not isinstance(scene, str) or not scene:
        raise ValueError("scene_id must name the publisher scene.")
    xyz = vector(episode["start_position"], 3, "start_position")
    q = vector(episode["start_rotation"], 4, "start_rotation")
    if not math.isclose(sum(x * x for x in q), 1, abs_tol=1e-4):
        raise ValueError("start_rotation must be a unit quaternion.")
    sign = 1 if next(x for x in q if x) > 0 else -1
    return Start(scene, xyz, tuple(sign * x if x else 0.0 for x in q))


def enroll(episodes: Iterable[dict], rule: EnrollmentRule = EnrollmentRule()) -> dict[str, Any]:
    """Group by exact published scene and full pose, keeping language and distance exclusions explicit."""
    routes = {}
    by_start = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    episode_keys = set()
    total = used = 0
    for episode in episodes:
        total += 1
        if not isinstance(episode, dict):
            raise ValueError(f"Episode {total} is not a JSON object.")
        if rule.language:
            instruction = episode.get("instruction")
            lang = instruction.get("language") if isinstance(instruction, dict) else None
            requested = rule.language.casefold()
            if not isinstance(lang, str) or not (
                lang.casefold() == requested or lang.casefold().startswith(requested + "-")
            ):
                continue
        pose = start_pose(episode)
        tid = identifier(episode["trajectory_id"], "trajectory_id")
        eid = identifier(episode["episode_id"], "episode_id")
        if (pose.scene, eid) in episode_keys:
            raise ValueError(f"Duplicate episode_id in scene: {eid}")
        episode_keys.add((pose.scene, eid))
        goals = episode["goals"]
        if not isinstance(goals, list) or len(goals) != 1 or not isinstance(goals[0], dict):
            raise ValueError(f"Episode {eid}: expected one named publisher destination.")
        center = vector(goals[0]["position"], 3, "goal position")
        if routes.setdefault((pose.scene, tid), (pose, center)) != (pose, center):
            raise ValueError(f"Paraphrases of trajectory {tid} disagree on start or destination.")
        by_start[pose][center][tid].append(eid)
        used += 1

    enrolled = []
    before = Counter()
    after = Counter()
    excluded_goals = 0
    for pose, all_goals in sorted(by_start.items()):
        before[len(all_goals)] += 1
        eligible = [
            (center, route_rows)
            for center, route_rows in sorted(all_goals.items())
            if math.dist(pose.position, center) > rule.outside_radius_m
        ]
        excluded_goals += len(all_goals) - len(eligible)
        if len(eligible) < rule.min_goals:
            continue
        after[len(eligible)] += 1
        group = [
            {
                "position": list(center),
                "prior_numerator": 1,
                "prior_denominator": len(eligible),
                "routes": [
                    {"trajectory_id": tid, "episode_ids": sorted(ids)}
                    for tid, ids in sorted(route_rows.items())
                ],
            }
            for center, route_rows in eligible
        ]
        enrolled.append(
            {
                "scene_id": pose.scene,
                "start_position": list(pose.position),
                "start_rotation": list(pose.rotation),
                "goals": group,
            }
        )
    return {
        "schema": "navwitness.goal-roster.v1",
        "selection": {
            "min_goals": rule.min_goals,
            "outside_euclidean_radius_m": rule.outside_radius_m,
            "language_prefix": rule.language,
            "reset_matching": "exact-scene-position-and-sign-equivalent-quaternion",
            "prior": "uniform-over-distinct-eligible-goal-centers",
        },
        "counts": {
            "source_episodes": total,
            "language_matched_episodes": used,
            "distinct_routes": len(routes),
            "exact_pose_groups": len(by_start),
            "eligible_starts": len(enrolled),
            "excluded_near_reset_goal_centers": excluded_goals,
            "raw_distinct_goal_counts": dict(sorted(before.items())),
            "eligible_goal_counts": dict(sorted(after.items())),
        },
        "starts": enrolled,
    }


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("annotations", type=Path, help="Publisher episodes JSON or .json.gz")
    p.add_argument(
        "--language", help="Optional case-insensitive language prefix, e.g. en for English RxR"
    )
    p.add_argument("--min-goals", type=int, default=3)
    p.add_argument(
        "--outside-radius-m",
        type=float,
        default=3.001,
        help="Retain goal centers at strictly greater Euclidean distance (default: 3.001 m)",
    )
    p.add_argument(
        "--counts-only", action="store_true", help="Omit original scene, pose and goal details"
    )
    args = p.parse_args()
    try:
        raw = args.annotations.read_bytes()
        decoded = gzip.decompress(raw) if raw.startswith(b"\x1f\x8b") else raw
        source = json.loads(decoded)
        if not isinstance(source, dict) or not isinstance(source.get("episodes"), list):
            raise ValueError("Expected a publisher JSON object containing an episodes list.")
        result = enroll(
            source["episodes"], EnrollmentRule(args.min_goals, args.outside_radius_m, args.language)
        )
        result["source_sha256"] = sha256(raw).hexdigest()
        if args.counts_only:
            del result["starts"]
        print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError, EOFError) as err:
        print(f"navwitness-goals: {err}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
