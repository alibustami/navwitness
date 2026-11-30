"""Check the five public v1.1 numerical configurations using the Python standard library."""

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def verify(folder=HERE):
    def rows(name):
        with (folder / (name + ".csv")).open(newline="") as stream:
            return list(csv.DictReader(stream))

    truth = {"true": True, "false": False}
    matrix = rows("checkpoint-openings")
    cells = {(int(r["deadline"]), r["opening"], r["guide"]): truth[r["reachable"]] for r in matrix}
    assert len(cells) == len(matrix) == 24
    guides = ("left-guide", "right-guide")
    for i, guide in enumerate(guides):
        assert [m for m in "FLRS" if cells[8, m, guide]] == ["LR"[i]]
        assert all(cells[10, m, guide] for m in "FLR")
    trials = rows("checkpoint-drives")
    assert len(trials) == len({(r["timing"], r["guide"], r["repeat"]) for r in trials}) == 12
    for r in trials:
        assert cells[8, r["opening"], r["guide"]] == truth[r["retained"]]
        assert int(r["contacts"]) == 0
    field = {}
    for condition in ("full", "prefix"):
        arm = [r for r in trials if r["timing"] == condition]
        assert len(arm) == 6
        field[condition] = [
            sum(truth[r[k]] for r in arm)
            for k in ("retained", "entered_with_spare_stop", "voluntary_correct_stop")
        ]
    assert field == {"full": [5, 5, 0], "prefix": [3, 3, 0]}
    timing = {}
    for condition in ("early", "late"):
        arm = [r for r in rows("early-goal-drives") if r["timing"] == condition]
        assert len(arm) == 3
        timing[condition] = [
            sum(int(r[k]) for r in arm)
            for k in ("assigned", "viable_h20", "clean_correct_stop_h40")
        ]
    assert timing == {"early": [18, 11, 5], "late": [18, 6, 2]}
    enrollment = {r["disposition"]: int(r["pairs"]) for r in rows("oblique-enrollment")}
    assert enrollment == {"qualified": 22, "geometry": 20, "optics": 13, "exact_return": 5}
    altered = {}
    for r in rows("oblique-encoder-choices"):
        c = [int(r[k]) for k in ("correct", "rival", "abstain", "unobserved")]
        assert sum(c) == int(r["assigned"]) == 120 and c[3] == 76
        if (r["view"], r["reference"]) == ("changed", "earlier"):
            altered[r["encoder"]] = c
        else:
            assert c == [44, 0, 0, 76]
    assert altered == {"Faster R-CNN ROI": [26, 14, 4, 76], "Swin-T": [32, 8, 4, 76]}
    return dict(
        physical_cells=len(cells),
        checkpoint_retained_entered_stopped=field,
        early_goal_assigned_viable_stopped=timing,
        chair_enrollment=enrollment,
        changed_earlier_correct_rival_abstain_missing=altered,
    )


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
