"""Original NavWitness procedural geometry (metres)."""

import json
import struct

import numpy as np


def box(x0, y0, z0, x1, y1, z1):
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return [[v[i], v[j], v[k]] for a, b, c, d in faces for i, j, k in ((a, b, c), (a, c, d))]


def chair():
    tris = box(-0.2, 0.4, -0.2, 0.2, 0.45, 0.2) + box(-0.2, 0.45, -0.2, 0.2, 0.80, -0.16)
    for x in (-0.18, 0.18):
        for z in (-0.18, 0.18):
            tris += box(x - 0.018, 0, z - 0.018, x + 0.018, 0.4, z + 0.018)
    return tris


def glb(tris, color):
    xyz = np.asarray(tris, dtype="<f4").reshape(-1, 3)
    tri = xyz.reshape(-1, 3, 3)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    normal = np.repeat(n / np.linalg.norm(n, axis=1)[:, None], 3, axis=0).astype("<f4")
    blob = xyz.tobytes() + normal.tobytes()
    spec = {
        "asset": {"version": "2.0", "generator": "NavWitness original compact geometry"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0}],
        "meshes": [
            {"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "material": 0, "mode": 4}]}
        ],
        "materials": [
            {
                "pbrMetallicRoughness": {
                    "baseColorFactor": [*color, 1.0],
                    "metallicFactor": 0.0,
                    "roughnessFactor": 1.0,
                },
                "doubleSided": True,
            }
        ],
        "buffers": [{"byteLength": len(blob)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": offset, "byteLength": xyz.nbytes, "target": 34962}
            for offset in (0, xyz.nbytes)
        ],
        "accessors": [
            {
                "bufferView": 0,
                "componentType": 5126,
                "count": len(xyz),
                "type": "VEC3",
                "min": xyz.min(axis=0).tolist(),
                "max": xyz.max(axis=0).tolist(),
            },
            {"bufferView": 1, "componentType": 5126, "count": len(normal), "type": "VEC3"},
        ],
    }
    doc = json.dumps(spec, separators=(",", ":")).encode()
    doc += b" " * (-len(doc) % 4)
    return (
        struct.pack("<4sII", b"glTF", 2, 28 + len(doc) + len(blob))
        + struct.pack("<I4s", len(doc), b"JSON")
        + doc
        + struct.pack("<I4s", len(blob), b"BIN\x00")
        + blob
    )
