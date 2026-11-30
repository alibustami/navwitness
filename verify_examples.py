"""Replay six scored experiments using the public evaluator with no external dependencies."""

import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def check():
    lines = (ROOT / "SHA256SUMS").read_text().splitlines()
    for line in lines:
        expected, filename = line.split("  ", 1)
        assert hashlib.sha256((ROOT / filename).read_bytes()).hexdigest() == expected, filename

    script = ROOT / "navwitness_metrics" / "evaluate.py"
    spec = importlib.util.spec_from_file_location("evaluator", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    outcomes = {}
    for case in sorted((ROOT / "examples").glob("*.json")):
        raw = case.read_bytes()
        cli = [sys.executable, "-ISB", str(script)]
        file_result = subprocess.check_output([*cli, case])
        pipe_result = subprocess.check_output([*cli, "-"], input=raw)
        observed = module.score(json.loads(raw))
        assert file_result == pipe_result and json.loads(file_result) == observed
        outcomes[case.stem] = observed
    assert set(outcomes) == {
        "rd-latest",
        "pol-registered",
        "pol-earlier",
        "pol-capped",
        "cgr-specialist",
        "cgr-withheld",
    }
    rd = outcomes["rd-latest"]["coverage"]
    assert (
        rd["assigned_units"],
        rd["complete_eligible_units"],
        rd["observed_main"],
        rd["eligible_unit_mean_pp"],
    ) == (8, 2, 32, 100)
    cgr = outcomes["cgr-specialist"]["coverage"]
    assert (cgr["complete_eligible_units"], cgr["observed_main"], cgr["eligible_unit_mean_pp"]) == (
        2,
        8,
        0,
    )
    held = outcomes["cgr-withheld"]["coverage"]
    assert (held["assigned_main"], held["observed_main"], held["eligible_unit_mean_pp"]) == (
        4,
        0,
        None,
    )
    cells = outcomes["pol-capped"]["units"]
    assert sum(item["evidence_counts"].get("witnessed", 0) for item in cells) == 11
    assert sum(item["evidence_counts"].get("unresolved", 0) for item in cells) == 13
    assert outcomes["pol-registered"]["coverage"]["assigned_action_world_cells"] == 72
    assert outcomes["pol-earlier"]["coverage"]["assigned_action_world_cells"] == 72
    return {name: result["coverage"] for name, result in outcomes.items()}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, sort_keys=True))
