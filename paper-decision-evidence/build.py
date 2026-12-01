"""Build the IEEE PDF and reproduce its editable figure sources with cached Tectonic."""

import argparse
import os
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ENV = {**os.environ, "SOURCE_DATE_EPOCH": "1795996800", "RAYON_NUM_THREADS": "1"}


def compile_tex(main: Path, destination: Path) -> Path:
    destination.mkdir(exist_ok=True, parents=True)
    command = [
        "tectonic",
        "--untrusted",
        "--only-cached",
        "-Z",
        "deterministic-mode",
        "--keep-logs",
        "--outdir",
        str(destination.resolve()),
        main.name,
    ]
    result = subprocess.run(
        command, cwd=main.parent, env=ENV, text=True, capture_output=True, check=False
    )
    log = destination / (main.stem + ".log")
    warnings = (
        "Overfull",
        "There were undefined",
        "Token not allowed in a PDF string",
        "Missing character:",
        "multiply defined",
        "LaTeX Error",
    )
    if result.returncode or not log.exists():
        raise RuntimeError(f"{main.name} compilation failed: {result.stderr}")
    for line in log.read_text(errors="replace").splitlines():
        if any(key in line for key in warnings):
            raise ValueError(f"{main.name}: {line}")
    return destination / (main.stem + ".pdf")


def build(destination: Path, figures: bool = False) -> Path:
    destination.mkdir(parents=True, exist_ok=True)
    if figures:
        with TemporaryDirectory(dir=destination) as tmp:
            article = Path(tmp)
            for source in HERE.glob("*.tex"):
                shutil.copyfile(source, article / source.name)
            for source in sorted((HERE / "figure-source").glob("*.tex")):
                compile_tex(source, article / "figures")
            pdf = compile_tex(article / "main.tex", destination)
    else:
        pdf = compile_tex(HERE / "main.tex", destination)
    target = destination / "candidate.pdf"
    shutil.copyfile(pdf, target)
    return target


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--figures", action="store_true")
    args = cli.parse_args()
    print(build(args.output, args.figures))
