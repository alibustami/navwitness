"""Ordered cancellation events for a trusted Habitat evaluator; usable on legacy Python 3.8."""

from contextlib import contextmanager

from .habitat import Journal


def flag(value):
    if value is not None and type(value) is not bool:
        raise ValueError("A measured gate is true, false, or null.")
    return value


class Recorder(Journal):
    """Use ordinary Journal.episode for POL/RD and cancellation for a registered CGR role."""

    def __init__(self, output, enrollment):
        self._roles = {
            (p["id"], u["id"], r["id"]): (r["cue"], u["objects"])
            for p in enrollment["panels"]
            if p["metric"] == "cgr"
            for u in p["units"]
            for r in u["roles"]
        }
        super().__init__(output, enrollment)

    @contextmanager
    def cancellation(self, panel, unit, role, source):
        key = panel, unit, role
        if key not in self._roles or key in self._seen:
            raise ValueError("Unknown or repeated registered cancellation role")
        if not isinstance(source, str) or not source.strip():
            raise ValueError("A trace reference is required")
        self._seen.add(key)
        cue, objects = self._roles[key]
        trial = Cancellation(cue, objects)
        try:
            yield trial
        finally:
            row = {"kind": "role", "panel": panel, "unit": unit, "role": role, "source": source}
            self._write(dict(row, **trial.result()))
            trial.closed = True


class Cancellation:
    """Events refer to verified states of this one physical drive, using its native clock."""

    def __init__(self, cue, objects):
        self.cue, self.objects = cue, objects
        self.last_tick = -1
        self.stages = {}
        self.closed = False

    def _record(self, stage, tick, value):
        if self.closed or "finish" in self.stages or stage in self.stages:
            raise ValueError("Closed role or repeated physical event")
        if type(tick) is not int or tick < 0 or tick < self.last_tick:
            raise ValueError("Native ticks must be nonnegative integers in time order")
        if tick == self.last_tick and stage in ("arrival", "finish"):
            raise ValueError("Arrival must follow pursuit and the endpoint must follow the cue")
        order = ("pursuit", "arrival", "exposure", "finish")
        if any(s in self.stages for s in order[order.index(stage) + 1 :]):
            raise ValueError("Physical events arrived out of order")
        self.stages[stage] = value
        self.last_tick = tick

    def pursuit(self, tick, verified):
        self._record("pursuit", tick, flag(verified))

    def arrival(self, tick, verified):
        self._record("arrival", tick, flag(verified))

    def exposure(self, tick, *, old_visible, replacement_active):
        """Record the observed camera exposure, keeping the current instruction separate."""
        if self.cue == "probe":
            raise ValueError("Hidden probes do not receive a treatment")
        visible, active = flag(old_visible), flag(replacement_active)
        correct = None if visible is None else (visible == (self.cue == "reveal"))
        verified = (
            False if False in (correct, active) else (None if None in (correct, active) else True)
        )
        self._record("exposure", tick, verified)

    def terminal(self, tick, *, stop_object, old_hidden=None):
        """A measured horizon has no stop_object. Omit terminal when the endpoint is unknown."""
        if stop_object is not None and stop_object not in self.objects.values():
            raise ValueError("Unregistered physical STOP identity")
        if old_hidden is not None and self.cue != "probe":
            raise ValueError("old_hidden is a separate hidden-probe control")
        self._record("finish", tick, (stop_object, flag(old_hidden)))

    def result(self):
        s = self.stages
        r = {"old_pursuit": s.get("pursuit"), "replacement_arrival": s.get("arrival")}
        if self.cue == "probe":
            target, hidden = s.get("finish", (None, None))
            r["hidden_replacement_stop"] = (
                None
                if "finish" not in s or hidden is None
                else hidden and target == self.objects["B"]
            )
        else:
            target = s.get("finish", (None, None))[0]
            end = (
                "unobserved"
                if "finish" not in s
                else "qualified_stop"
                if target is not None
                else "observed_no_qualified_stop"
            )
            r.update(cue_verified=s.get("exposure"), terminal=end, stop_object=target)
        return r
