"""Replay the numerical and scoring checks from a NavWitness checkout without a network."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parent


def read_report(script):
    return json.loads(subprocess.check_output([sys.executable, "-ISB", str(script)]))


def verify_file(path, expected):
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f"Unexpected file contents: {path.name}")


def main():
    for line in (ROOT / "release/SHA256SUMS").read_text().splitlines():
        expected, rel = line.split("  ", 1)
        verify_file(ROOT / rel, expected)

    with TemporaryDirectory() as directory:
        target = Path(directory)
        with ZipFile(ROOT / "release/navwitness-data-v1.0.zip") as data:
            for member in data.infolist():
                # The versioned dataset is a flat archive of regular text files.
                if member.filename != Path(member.filename).name or member.is_dir():
                    raise ValueError("Unexpected directory in the numerical dataset")
                (target / member.filename).write_bytes(data.read(member))
        measurements = read_report(target / "verify.py")
    coverage = read_report(ROOT / "verify_examples.py")
    followup = read_report(ROOT / "research-data/verify_research.py")
    figures_dir = ROOT / "paper"
    figures = json.loads((figures_dir / "figures.json").read_bytes())
    for name, info in figures.items():
        verify_file(figures_dir / name, info["sha256"])
    print(json.dumps({"worked_examples": list(coverage), "verified_figures": len(figures),
                      "numerical_replay": measurements, "research_v1_1": followup}, indent=2))


if __name__ == "__main__":
    main()
