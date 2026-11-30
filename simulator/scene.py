"""Habitat-Sim/Bullet floor, static chairs and optical target marker."""
import hashlib
import json
import math

import habitat_sim as hs
from habitat_sim.utils.common import quat_from_angle_axis
import magnum as mn
import numpy as np

from geometry import box, chair, glb

COLORS = {"chair": (0.33, 0.27, 0.16)}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def code(j):
    return (json.dumps(j, sort_keys=True, allow_nan=False) + "\n").encode()


def configuration(root, margin):
    # Original author geometry has no external surface, mesh or texture dependency.
    floor = root / "known-floor.glb"
    floor.write_bytes(glb(box(-6, -0.10, -6, 6, 0, 6), (0.35, 0.6, 0.4)))
    dataset = root / "known.scene_dataset_config.json"
    dataset.write_bytes(
        code(
            {
                "stages": {
                    "paths": {".glb": [floor.name]},
                    "default_attributes": {
                        "up": [0, 1, 0],
                        "front": [0, 0, -1],
                        "origin": [0, 0, 0],
                        "margin": margin,
                        "shader_type": "flat",
                    },
                },
                "objects": {},
                "scene_instances": {"default_attributes": {"default_lighting": "no_lights"}},
            }
        )
    )
    physics = root / "world.physics_config.json"
    physics.write_bytes(
        code({"physics_simulator": "bullet", "gravity": [0, -9.81, 0], "timestep": 1 / 60})
    )
    sc = hs.SimulatorConfiguration()
    sc.scene_id = str(floor)
    sc.scene_dataset_config_file = str(dataset)
    sc.enable_physics = True
    sc.physics_config_file = str(physics)
    sc.load_semantic_mesh = False
    sc.force_separate_semantic_scene_graph = False
    ac = hs.agent.AgentConfiguration(height=1.5, radius=0.1)
    specs = []
    for name, kind in (
        ("rgb", hs.SensorType.COLOR),
        ("square", hs.SensorType.COLOR),
        ("depth", hs.SensorType.DEPTH),
        ("instance", hs.SensorType.SEMANTIC),
    ):
        s = hs.CameraSensorSpec()
        s.uuid = name
        s.sensor_type = kind
        s.resolution = [256, 256] if name == "square" else [480, 640]
        s.hfov = mn.Deg(90 if name == "square" else 79)
        s.position = [0, 1.25, 0]
        specs.append(s)
    ac.sensor_specifications = specs
    return hs.Configuration(sc, [ac]), sha(floor)


class World:
    def __init__(self, root, centers, start, yaw, colors, seed):
        config, self.floor_digest = configuration(root, 0)
        self.sim = hs.Simulator(config)
        self.sim.seed(seed)
        self.root = root
        self.centers = centers
        self.props = []
        self.ids = [61901, 61902]
        for i, (center, color) in enumerate(zip(centers, colors)):
            self.props.append(
                self.asset("chair-" + str(i), chair(), COLORS[color], center, self.ids[i], True)
            )
        settings = hs.NavMeshSettings()
        settings.set_defaults()
        settings.agent_radius = 0.1
        settings.agent_height = 1.5
        if not self.sim.recompute_navmesh(self.sim.pathfinder, settings, True):
            raise ValueError("Native navmesh did not build")
        self.start = hs.AgentState()
        self.start.position = self.sim.pathfinder.snap_point(np.array(start, dtype=np.float32))
        self.start.rotation = quat_from_angle_axis(math.radians(yaw), np.array([0.0, 1.0, 0.0]))
        self.agent = self.sim.initialize_agent(0, self.start)
        actions = self.agent.agent_config.action_space
        actions["move_forward"].actuation.amount = 0.25
        for name in ("turn_left", "turn_right"):
            actions[name].actuation.amount = 15
        self.marker = None

    def asset(self, name, geometry, color, center, sem, collidable):
        mesh = self.root / (name + ".glb")
        mesh.write_bytes(glb(geometry, color))
        cfg = self.root / (name + ".object_config.json")
        cfg.write_text(
            json.dumps(
                {
                    "render_asset": mesh.name,
                    "collision_asset": mesh.name,
                    "shader_type": "flat",
                    "COM": [0, 0, 0],
                    "mass": 1,
                    "margin": 0,
                    "up": [0, 1, 0],
                    "front": [0, 0, -1],
                    "is_collidable": collidable,
                }
            )
        )
        tm = self.sim.get_object_template_manager()
        (i,) = tm.load_configs(str(cfg))
        template = tm.get_template_by_id(i)
        template.is_collidable = collidable
        tm.register_template(template, template.handle)
        obj = self.sim.get_rigid_object_manager().add_object_by_template_handle(template.handle)
        obj.motion_type = hs.physics.MotionType.KINEMATIC
        obj.translation = mn.Vector3(*center)
        obj.semantic_id = sem
        if collidable:
            obj.motion_type = hs.physics.MotionType.STATIC
        if not np.allclose(np.asarray(obj.translation), center, atol=1e-6, rtol=0):
            raise ValueError("Native collider did not adopt the registered location")
        if hasattr(obj, "collidable") and bool(obj.collidable) != collidable:
            raise ValueError("Collider flag mismatch")
        if not hasattr(self, "collider_flags"):
            self.collider_flags = {}
        self.collider_flags[name] = bool(tm.get_template_by_handle(template.handle).is_collidable)
        if self.collider_flags[name] != collidable:
            raise ValueError("Registered native collider flag mismatch")
        return obj

    def reset(self):
        self.agent.set_state(self.start, reset_sensors=True)

    def step(self, action):
        name = {"F": "move_forward", "L": "turn_left", "R": "turn_right"}[action]
        return bool(self.agent.act(name))

    def advance(self, count):
        for _ in range(count):
            self.sim.step_physics(1 / 60)

    def reveal(self, side):
        if self.marker is None:
            self.marker = self.asset(
                "answer-tab",
                box(-0.12, 0.82, -0.04, 0.12, 1.12, 0.04),
                (0.0, 0.90, 0.08),
                self.centers[side],
                61903,
                False,
            )
        else:
            self.marker.translation = mn.Vector3(*self.centers[side])

    def ranges(self):
        x, _, z = self.agent.get_state().position
        return [math.hypot(x - v[0], z - v[2]) for v in self.centers]
