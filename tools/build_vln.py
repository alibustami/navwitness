"""Build NavWitness's Python 3.11+ offline application from this checkout."""

import argparse
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

SCORER = (
    "navwitness_metrics/__init__.py",
    "navwitness_metrics/benchmark.py",
    "navwitness_metrics/evaluate.py",
)


def build(root, output):
    package = root / "navwitness_vln"
    members = {
        str(p.relative_to(root)): p.read_bytes()
        for p in package.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }
    members.update({n: (root / n).read_bytes() for n in (*SCORER, "LICENSE", "NOTICE")})
    members["SOURCES.md"] = (package / "NOTICE.md").read_bytes()
    members["__main__.py"] = b"from navwitness_vln.cli import main\nmain()\n"
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w") as archive:
        for name, data in sorted(members.items()):
            row = ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            row.create_system = 3
            row.external_attr = 0o100644 << 16
            archive.writestr(row, data, compress_type=ZIP_STORED, compresslevel=9)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(Path(__file__).resolve().parents[1], args.output)
