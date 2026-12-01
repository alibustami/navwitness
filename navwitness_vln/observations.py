"""Replay observed transitions from the bundled, authored physical controls."""

import json
from pathlib import Path

from .recorder import Recorder


def exclusive(distances, radius=0.92):
    within = [target for target, distance in distances.items() if distance <= radius]
    return within[0] if len(within) == 1 else None


def capture_motors(journal, rows):
    for row in rows:
        with journal.episode(
            row["panel"], row["unit"], row["role"], row["source"], row["metric"]
        ) as trace:
            for command in row["applied_motors"]:
                # The original actuation has already returned; the offline callback returns its motor.
                trace.apply(command, str, command)
            if row["metric"] == "rd":
                held = (
                    row["applied_motors"][-1] == "S"
                    and row["hold_samples"] == 31
                    and row["stable_half_second"]
                    and row["no_collisions"]
                )
                trace.terminal(exclusive(row["terminal_ranges_m"]) if held else None)


def capture_cancellation(journal, rows):
    for role, row in rows.items():
        with journal.cancellation("reminder-control", row["unit"], role, row["source"]) as trial:
            old = (
                row["old_gain_m"] >= 0.15
                and row["old_selective_gain_m"] >= 0.075
                and row["outside_replacement_at_update"]
                and row["old_turned_and_advanced"]
            )
            trial.pursuit(row["update_tick"], old)
            trial.arrival(row["arrival_tick"], exclusive(row["arrival_ranges_m"]) == "B")
            visible = row["old_visible_in_delivered_camera"]
            probe = row["cue"] == "probe"
            if not probe:
                trial.exposure(
                    row["arrival_tick"],
                    old_visible=visible,
                    replacement_active=row["new_instruction_still_active"],
                )
            held = (
                row["terminal_action_was_stop"] and row["held_samples"] == 31 and row["no_contacts"]
            )
            trial.terminal(
                row["stop_tick"],
                stop_object=exclusive(row["terminal_ranges_m"]) if held else None,
                old_hidden=(not visible) if probe and visible is not None else None,
            )


def reconstruct(suite, reference, motors, cancellation, destination):
    """Retain the independently certified controls and separately published ordinary-policy roles."""
    path = Path(destination)
    registered = [json.loads(line) for line in reference.splitlines()]
    with Recorder(path, suite) as journal:
        capture_motors(journal, motors)
        capture_cancellation(journal, cancellation)
    generated = [json.loads(line) for line in path.read_text().splitlines()]
    retained = [
        r
        for r in registered
        if r["kind"] == "controls" or (r["kind"] == "role" and r["panel"] == "navila-openings")
    ]
    if generated[0] != registered[0]:
        raise ValueError("Fixture enrollment differs from its original journal")
    return (
        "\n".join(
            json.dumps(row, separators=(",", ":"), allow_nan=False) for row in generated + retained
        )
        + "\n"
    )
