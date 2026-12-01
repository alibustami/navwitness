"""Rebuild the offline scorer, check the typed controls, and test both published prediction formats."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/adoption/navwitness-vln.pyz"
EXPECTED = {
    "forward-control": (1, 1, 2, 2, 0),
    "turn-control": (1, 1, 2, 2, 50),
    "interrupted-control": (1, 1, 1, 0, None),
    "reference-control": (1, 1, 8, 8, 100),
    "navila-openings": (6, 6, 12, 12, 50),
    "reminder-control": (2, 2, 8, 8, 0),
}


def main():
    with TemporaryDirectory() as temp:
        root = Path(temp)
        rebuilt = root / "rebuilt.pyz"
        subprocess.run([sys.executable, "-ISB", ROOT / "tools/build_vln.py", rebuilt], check=True)
        assert SOURCE.read_bytes() == rebuilt.read_bytes()

        def score(*args):
            return json.loads(
                subprocess.check_output([sys.executable, "-ISB", rebuilt, *args], cwd=root)
            )

        demo = score("demo")
        fields = ("assigned_units", "eligible_units", "assigned", "observed", "estimate_pp")
        cards = demo["independent_control_panels"]
        assert {r["panel"]: tuple(r[k] for k in fields) for r in cards} == EXPECTED
        fixtures = root / "inputs"
        score("examples", fixtures)
        assert score("panels", fixtures / "suite.json", fixtures / "journal.jsonl") == cards
        for fmt, suffix in (("r2r", "json"), ("rxr", "jsonl")):
            request = ["episode", fmt, fixtures / f"{fmt}.{suffix}", "1"]
            ordinary = score(*request)
            assert ordinary["official_metrics"] is None and all(
                x["status"] == "unmeasured" for x in ordinary["diagnostics"].values()
            )
            supplemented = score(
                *request,
                "--suite",
                fixtures / "suite.json",
                "--journal",
                fixtures / "journal.jsonl",
                "--binding",
                fixtures / f"{fmt}-binding.json",
            )
            values = {name: row["estimate_pp"] for name, row in supplemented["diagnostics"].items()}
            assert values == {"pol": 50, "rd": None, "cgr": None}
    print(
        json.dumps(
            {"control_panels": len(cards), "prediction_formats": 2, "source_rebuild": "exact"}
        )
    )


if __name__ == "__main__":
    main()
