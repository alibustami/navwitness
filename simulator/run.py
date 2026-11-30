"""Replay both hidden requests of the first registered two-chair placement in native Habitat-Sim."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[name] = "1"

import habitat_sim
import magnum as mn
import numpy as np
from PIL import Image

from scene import World

HERE = Path(__file__).resolve().parent
GOALS = [[-0.68, 0, -1.75], [0.68, 0, -1.75]]
OPENINGS = "FLRS"
HIDDEN = mn.Vector3(0, -5, 0)
HORIZON = 8


def frame(world, folder, name):
    sensors = world.sim.get_sensor_observations()
    rgb = np.ascontiguousarray(sensors["rgb"][:, :, :3])
    ids = np.asarray(sensors["instance"])
    Image.fromarray(rgb).save(folder / (name + ".png"))
    return {
        "rgb_sha256": sha256(rgb.tobytes()).hexdigest(),
        "marker_pixels": int(np.count_nonzero(ids == 61903)),
        "chair_pixels": [int(np.count_nonzero(ids == key)) for key in (61901, 61902)],
    }


def walk(world, side, movements, timed=False):
    world.reset()
    world.marker.translation = HIDDEN
    for index, action in enumerate(movements):
        collision = world.step(action)
        if index == 0:
            world.reveal(side)
        if timed:
            world.advance(15)
        if collision:
            return True
    return False


def sample_bounds(world, side):
    trace = sha256()
    counts = Counter()
    successes = Counter()
    best = {}
    for size in range(HORIZON):
        for actions in product("FLR", repeat=size):
            tape = "".join(actions) + "S"
            hit = walk(world, side, actions)
            distances = world.ranges()
            position = world.agent.get_state().position
            micrometres = [int(round(float(x) * 1_000_000)) for x in (*position, *distances)]
            trace.update((json.dumps([tape, bool(hit), micrometres], separators=(",", ":")) + "\n").encode())
            scored = not hit and distances[side] < 0.599 and distances[1 - side] > 0.601
            for budget in range(len(tape), HORIZON + 1):
                key = (budget, tape[0])
                counts[key] += 1
                if scored:
                    successes[key] += 1
                    if key not in best or (len(tape), tape) < (len(best[key]), best[key]):
                        best[key] = tape
    rows = []
    for budget in range(1, HORIZON + 1):
        rows.append({a: [counts[budget, a], successes[budget, a]] for a in OPENINGS})
    return rows, sorted(set(best.values())), trace.hexdigest()


def certify_stop(world, side, tape, folder):
    if walk(world, side, tape[:-1], timed=True):
        raise ValueError("Witness made contact: " + tape)
    end = frame(world, folder, "witness-" + tape)
    body = np.asarray(world.agent.scene_node.absolute_transformation()).copy()
    start = world.sim.get_world_time()
    for _ in range(30):
        world.advance(1)
        if not np.array_equal(body, np.asarray(world.agent.scene_node.absolute_transformation())):
            raise ValueError("Body drifted while stationary: " + tape)
    elapsed = world.sim.get_world_time() - start
    if not math.isclose(elapsed, 0.5, abs_tol=1e-5):
        raise ValueError("Stationary sample clock did not advance for 30 ticks")
    return {"end_frame": end, "ranges_m": [round(x, 6) for x in world.ranges()], "stationary_samples": 31}


def replay(side, folder):
    folder.mkdir()
    with TemporaryDirectory() as temp:
        world = World(Path(temp), GOALS, [0, 0, 0], 0, ["chair", "chair"], 877001)
        try:
            if world.sim.get_physics_simulation_library().name != "Bullet":
                raise RuntimeError("Install the Bullet-enabled Habitat-Sim package")
            opening = frame(world, folder, "opening")
            world.reveal(side)
            if world.collider_flags["answer-tab"]:
                raise ValueError("The instruction marker changed the collision geometry")
            world.marker.translation = HIDDEN
            if world.step("F"):
                raise ValueError("Unexpected first-motor contact")
            before = frame(world, folder, "after-forward")
            world.reveal(side)
            marked = frame(world, folder, "goal-revealed")
            if (not all(opening["chair_pixels"]) or opening["marker_pixels"] or before["marker_pixels"]
                    or not marked["marker_pixels"]):
                raise ValueError("Goal disclosure did not match the native camera")
            rows, tapes, trace = sample_bounds(world, side)
            return {"trace_micrometres_sha256": trace, "opening": opening, "after_forward": before, "revealed": marked, "table": rows,
                    "witnesses": {t: certify_stop(world, side, t, folder) for t in tapes}}
        finally:
            world.sim.close()


def check(actual, expected, strict):
    if isinstance(expected, dict):
        if actual.keys() != expected.keys():
            raise ValueError("Different fields in the native result")
        for key in expected:
            if not strict and key in {"rgb_sha256", "trace_micrometres_sha256", "chair_pixels", "marker_pixels"}:
                continue
            check(actual[key], expected[key], strict)
    elif isinstance(expected, list):
        if len(actual) != len(expected):
            raise ValueError("Different number of assignments in the native result")
        for measured, reference in zip(actual, expected):
            check(measured, reference, strict)
    elif isinstance(expected, float):
        if not math.isclose(actual, expected, abs_tol=1e-5):
            raise ValueError("Native ranges disagree: %r vs %r" % (actual, expected))
    elif actual != expected:
        raise ValueError("Measured value differs from the archive: %r vs %r" % (actual, expected))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("new_directory", type=Path)
    cli.add_argument("--exact-rgb", action="store_true", help="also require original RGB digests, semantic pixels and all per-tape micrometre measurements")
    options = cli.parse_args()
    if habitat_sim.__version__ != "0.2.4":
        raise RuntimeError("The physical reference requires Habitat-Sim 0.2.4")
    out = options.new_directory
    out.mkdir(parents=True, exist_ok=False)
    measured = [replay(side, out / name) for side, name in enumerate(("left", "right"))]
    retained = [{a: sum(world["table"][h][a][1] > 0 for world in measured) / 2
                 for a in OPENINGS} for h in range(HORIZON)]
    results = {"worlds": measured, "retained_mass_by_horizon": retained}
    (out / "measurements.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    expected = json.loads((HERE / "expected.json").read_text())
    check(results, expected, options.exact_rgb)
    if measured[0]["opening"]["rgb_sha256"] != measured[1]["opening"]["rgb_sha256"]:
        raise ValueError("The two blind initial images must match")
    print("Native replay passed: 3,280 words per hidden request; H8 retained mass " + json.dumps(retained[-1]))
    print("Exact archived RGB required:", options.exact_rgb)


if __name__ == "__main__":
    main()
