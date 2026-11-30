"""Build named preprint and two-column report from their editable public sources."""

import argparse
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

STYLE_SHA = "62f38cd8df7ad718796617595c8230da136fc83ea1d7e1ba80084113409ec957"
TARGETS = {"main.tex": "navwitness-paper.pdf", "ieee-report.tex": "navwitness-ieee-report.pdf"}


def build(source, style, destination):
    if sha256(style.read_bytes()).hexdigest() != STYLE_SHA:
        raise ValueError("Use corl_2026.sty from the official 2026 submission template")
    destination.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory() as temp:
        scratch = Path(temp)
        for name in source.glob("*.tex"):
            shutil.copyfile(name, scratch / name.name)
        shutil.copytree(source / "figures", scratch / "figures")
        shutil.copyfile(style, scratch / "corl_2026.sty")
        for root, target in TARGETS.items():
            cmd = ["tectonic", "--untrusted", "--only-cached", "-Z", "deterministic-mode", root]
            result = subprocess.run(cmd, cwd=scratch, capture_output=True, text=True,
                                    env={**os.environ, "SOURCE_DATE_EPOCH": "1795996800"})
            log = result.stdout + result.stderr
            if result.returncode or "undefined references" in log or "will not be correct" in log:
                raise RuntimeError(log[-4500:])
            shutil.copyfile(scratch / root.replace(".tex", ".pdf"), destination / target)
            (destination / target.replace(".pdf", ".log")).write_text(log)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("style", type=Path)
    p.add_argument("destination", type=Path)
    a = p.parse_args()
    build(Path(__file__).resolve().parent, a.style.resolve(), a.destination.resolve())
