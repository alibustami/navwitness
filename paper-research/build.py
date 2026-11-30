"""Reproduce the short conference PDF with the official CoRL 2026 style and cached Tectonic."""

import argparse
import os
import shutil
import subprocess
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
STYLE = "62f38cd8df7ad718796617595c8230da136fc83ea1d7e1ba80084113409ec957"


def build(style, output):
    if sha256(style.read_bytes()).hexdigest() != STYLE:
        raise ValueError("Provide the genuine CoRL 2026 style file named in README.md")
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as tmp:
        scratch = Path(tmp)
        for name in ("main.tex", "references.tex", "appendix.tex", "early.tex", "oblique.tex"):
            shutil.copyfile(HERE / name, scratch / name)
        shutil.copytree(HERE / "figures", scratch / "figures")
        shutil.copyfile(style, scratch / "corl_2026.sty")
        ret = subprocess.run(
            [
                "tectonic",
                "--untrusted",
                "--only-cached",
                "-Z",
                "deterministic-mode",
                "--keep-logs",
                "main.tex",
            ],
            cwd=scratch,
            check=False,
            capture_output=True,
            text=True,
            env=os.environ | {"SOURCE_DATE_EPOCH": "1795996800", "RAYON_NUM_THREADS": "1"},
        )
        log = (
            (scratch / "main.log").read_text(errors="replace")
            if (scratch / "main.log").exists()
            else ""
        )
        (output / "compile.log").write_text(ret.stdout + ret.stderr + "\n" + log)
        if ret.returncode or any(
            s in log
            for s in (
                "Overfull \\hbox",
                "Overfull \\vbox",
                "There were undefined references",
                "Token not allowed in a PDF string",
                "There were undefined citations",
            )
        ):
            raise ValueError("Inspect compile.log for a layout, reference, or build error")
        shutil.copyfile(scratch / "main.pdf", output / "candidate.pdf")
        return output / "candidate.pdf"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("style", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    build(a.style, a.output)
