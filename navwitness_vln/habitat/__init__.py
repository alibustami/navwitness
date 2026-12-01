"""Trusted evaluator-side NavWitness hooks. Compatible with legacy Habitat Python runtimes."""

import json
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path


class Journal:
    """Write one header-bound JSONL stream. Use one file per evaluator subprocess."""

    def __init__(self, output, enrollment):
        body = json.dumps(
            enrollment, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        )
        self._file = Path(output).open("x", encoding="utf-8")  # noqa: SIM115 – owned by Journal
        self._seen = set()
        self._write({"kind": "run", "suite_sha256": sha256(body.encode()).hexdigest()})

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self._file.close()

    def _write(self, record):
        self._file.write(json.dumps(record, allow_nan=False, separators=(",", ":")) + "\n")
        self._file.flush()

    def controls(self, panel, unit, source, **checks):
        """Emit organizer checks after independent eligibility and neutral-control observations."""
        key = (panel, unit, None)
        if key in self._seen:
            raise ValueError("Duplicate unit controls")
        self._seen.add(key)
        self._write(
            {"kind": "controls", "panel": panel, "unit": unit, "source": source, "checks": checks}
        )

    @contextmanager
    def episode(self, panel, unit, role, source, metric):
        """Log the first applied POL motor, or the physically adjudicated RD ending."""
        if metric not in ("pol", "rd"):
            raise ValueError("The live recorder currently implements POL and RD")
        key = (panel, unit, role)
        if key in self._seen or role is None:
            raise ValueError("Missing or duplicate role")
        self._seen.add(key)
        base = {"kind": "role", "panel": panel, "unit": unit, "role": role, "source": source}
        recorder = Episode(self, base, metric)
        try:
            yield recorder
        finally:
            if not recorder.recorded:
                if metric == "pol":
                    recorder._finish(first_applied_action=None)
                else:
                    recorder._finish(terminal="unobserved", stop_object=None)
            recorder._closed = True


class Episode:
    def __init__(self, journal, base, metric):
        self._journal = journal
        self._base = base
        self._metric = metric
        self.recorded = False
        self._closed = False

    def _finish(self, **values):
        if self.recorded or self._closed:
            raise ValueError("This role has already emitted its outcome")
        self._journal._write(dict(self._base, **values))
        self.recorded = True

    def apply(self, action, environment_step, *args, **kwargs):
        """Call the real evaluator action. Preserve its return and record only after it succeeds."""
        if self._closed:
            raise ValueError("An exited recording cannot dispatch movements")
        if not isinstance(action, str) or not action.strip():
            raise ValueError("An applied action requires a nonempty name")
        if self._metric == "rd" and self.recorded:
            raise ValueError("A terminal role cannot apply additional actions")
        result = environment_step(*args, **kwargs)
        if self._metric == "pol" and not self.recorded:
            self._finish(first_applied_action=action)
        return result

    def terminal(self, stop_object=None):
        """Finish a fully measured RD drive. Supply the first qualified physical object, if any."""
        if self._metric != "rd":
            raise ValueError("terminal() is reserved for the physical RD endpoint")
        if stop_object is not None and (not isinstance(stop_object, str) or not stop_object):
            raise ValueError("Use a nonempty physical object identifier")
        self._finish(
            terminal="qualified_stop" if stop_object else "observed_no_qualified_stop",
            stop_object=stop_object,
        )
