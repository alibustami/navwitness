"""Typeset the paired actual STOP count and physically feasible opening count in paper fonts."""

import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def render(rows, path):
    data = json.loads(Path(rows).read_bytes())
    cols = [(22, "Home 8"), (126, "Home 1"), (230, "Home 11"), (334, "All homes")]
    tex = [
        r"\documentclass{article}\usepackage[T1]{fontenc}\renewcommand{\rmdefault}{ptm}",
        r"\usepackage{tikz}\usepackage[paperwidth=431bp,paperheight=116bp,margin=0bp]{geometry}",
        r"\definecolor{early}{HTML}{23675B}\definecolor{late}{HTML}{995432}\definecolor{line}{HTML}{C1C4C2}",
        r"\pagestyle{empty}\begin{document}\noindent\begin{tikzpicture}[x=1bp,y=1bp,inner sep=0bp,outer sep=0bp,font=\fontsize{9}{10}\selectfont]",
        r"\path[use as bounding box] (0,0) rectangle (430,115);",
    ]

    def text(x, y, body):
        tex.append(rf"\node[anchor=west] at ({x},{y}) {{{body}}};")

    for (x, name), (k, r) in zip(cols, data.items()):
        text(x, 105, r"\bfseries " + name)
        maximum = r["n"]
        for j, (metric, label) in enumerate(
            [("viable", "Feasible by H20"), ("stop", "Stopped by H40")]
        ):
            off = 86 - 42 * j
            text(x, off, label)
            for cond, color, dy in [("early", "early", 10), ("late", "late", 20)]:
                n = r[metric][cond]
                tex.append(
                    rf"\draw[line,line width=0.5bp] ({x},{off - dy}) -- ({x + 55},{off - dy});"
                )
                if n:
                    tex.append(
                        rf"\draw[{color},line width=3bp] ({x},{off - dy}) -- ({x + 55 * n / maximum:.2f},{off - dy});"
                    )
                text(x + 59, off - dy, rf"\textcolor{{{color}}}{{{n}/{maximum}}}")
    text(
        22,
        7,
        r"\textcolor{early}{Upper bar: route before first motor}\quad\textcolor{late}{Lower bar: route after first motor}",
    )
    tex.append(r"\end{tikzpicture}\end{document}")
    with TemporaryDirectory() as directory:
        work = Path(directory)
        (work / "timing.tex").write_text("\n".join(tex))
        subprocess.run(
            ["tectonic", "--untrusted", "--only-cached", "-Z", "deterministic-mode", "timing.tex"],
            cwd=work,
            env=os.environ | {"SOURCE_DATE_EPOCH": "1795996800", "RAYON_NUM_THREADS": "1"},
            check=True,
            capture_output=True,
        )
        Path(path).write_bytes((work / "timing.pdf").read_bytes())


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
