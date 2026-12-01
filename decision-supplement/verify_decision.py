"""Verify the decision supplement offline, or bound wrong grounding from rounded scores."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

def rounding_interval(value):
    """Retain the reported precision, including trailing zeros."""
    value = Decimal(value)
    if not value.is_finite() or not 0 <= value <= 100:
        raise ValueError("A percentage must be finite and between zero and 100.")
    half = Decimal(1).scaleb(value.as_tuple().exponent) / 2
    return max(Decimal(0), value - half), min(Decimal(100), value + half)

def arrived_wrong(nav, grounding):
    p0, p1 = rounding_interval(nav)
    g0, g1 = rounding_interval(grounding)
    return max(Decimal(0), p0 - g1), min(p1, 100 - g0)

def verify():
    catalog = json.loads((HERE / "tables.json").read_text())
    def rows(name):
        record = catalog[name]
        file = HERE / record["file"]
        assert hashlib.sha256(file.read_bytes()).hexdigest() == record["sha256"]
        with file.open(newline="") as stream:
            data = list(csv.DictReader(stream))
        assert len(data) == record["rows"] and list(data[0]) == list(record["features"])
        return data

    homes = rows("reverie_grounding_buildings")
    total = {k: sum(int(r[k]) for r in homes) for k in homes[0] if k != "home"}
    assert len(homes) == 10 and all(int(r["rival_instructions"]) for r in homes)
    assert list(total.values()) == [1328, 3521, 485, 1253, 405, 1051]
    scored = {r["choice"]: r for r in rows("reverie_grounding_submissions")}
    assert scored["target"]["spl"] == scored["rival"]["spl"]
    assert scored["target"]["success_rate"] == scored["rival"]["success_rate"] == "1.0"
    assert abs(float(scored["rival"]["remote_grounding_success"]) - (1 - 1253 / 3521)) < 1e-12
    assert float(scored["target"]["remote_grounding_success"]) == 1
    board, = rows("reverie_leaderboard_summary")
    assert int(board["positive_lower_bounds"]) == int(board["submissions"]) == 130
    assert (Decimal(board["minimum_lower_bound_percentage"]), Decimal(board["maximum_lower_bound_percentage"])) == (Decimal("4.410"), Decimal("45.760"))
    nav = rows("navila_marked_loss_timing")
    assert len({(r["deployment"], r["clock"]) for r in nav}) == 4
    for row in nav:
        assert int(row["assignments"]) == int(row["attainable_at_reset"]) == 6
        assert int(row["lost_at_motor_2"]) == int(row["lost_at_motor_3"]) == 3
        expected = (6, 0, 0) if row["deployment"] == "fifo" else (0, 3, 3)
        assert tuple(int(row[k]) for k in ("blind_queue","informed_decode","informed_queue")) == expected
    moving = rows("moving_destination_reminders")
    counts = {(r["previous_goal"], r["reminder"]):int(r["held_green"]) for r in moving}
    assert counts == {("orange","shown"):0, ("orange","covered"):3, ("blue","shown"):3, ("blue","covered"):3}
    assert all(int(r["held_orange"]) == 0 and int(r["measured"]) == 3 for r in moving)
    coverage, = rows("moving_destination_coverage")
    assert list(map(int,coverage.values())) == [8,1,96,0,96,12,84]
    return {"building_counts":total,"leaderboard":board,"marked_loss_across_each_clock_and_deployment":{"motor_2":3,"motor_3":3},"green_stops_by_condition":{"/".join(k):v for k,v in counts.items()},"moving_coverage":coverage}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounded-scores",nargs=2,metavar=("NAV_PCT","RGS_PCT"))
    args = parser.parse_args()
    if args.rounded_scores:
        try:
            lo, hi = arrived_wrong(*args.rounded_scores)
        except (ValueError, InvalidOperation) as exc:
            parser.error(str(exc))
        print(f"Arrived with incorrect grounding, percent of all assignments: [{lo}, {hi}]")
    else:
        print(json.dumps(verify(), indent=2))
