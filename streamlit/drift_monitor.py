"""
Monitoring logic of the Pasteurization Challenge, Session 3 (Class 30).

It has no Streamlit code, so the live page and the replay tests run exactly the same monitor.

* Online baseline: one running mean of the temperature T per steady state, updated test-then-train.
* Drift detection: one ADWIN per steady state on the residual T - baseline, after a warm-up.
* Drift event: the new record type, distinct from the threshold alert.
* Threshold alert (Session 2): T outside 72 +/- 1 degC during Hold for 3 consecutive readings.
* Diagnosis: a rule on the set of steady states in which drift appeared.
"""
from collections import deque
from dataclasses import dataclass

import pandas as pd
from river import drift, stats

STEADY_STATES = ("Idle", "Hold", "Discharge")
SCENARIOS = ("nominal", "slow_heatup", "hold_undershoot", "sensor_dropout", "sensor_drift")

DELTA = 0.002    # ADWIN sensitivity
WARMUP = 20      # readings a state must exceed before its detector starts

HOLD_SETPOINT = 72.0
HOLD_LIMIT = 1.0
HOLD_PERSISTENCE = 3


@dataclass
class DriftEvent:
    """A detected change of the residual: evidence for diagnosis, not an alarm."""
    batch: str
    state: str
    time: float
    signal: str = "T"
    detector: str = "ADWIN"
    delta: float = DELTA


@dataclass
class ThresholdAlert:
    """A violation of a fixed limit, addressed to the operator."""
    batch: str
    state: str
    time: float
    value: float
    rule: str = "Hold: |T - 72| > 1 degC for 3 readings"
    severity: str = "critical"


class Monitor:
    """Consume one reading at a time and keep the baselines, detectors, and records."""

    def __init__(self, delta: float = DELTA, warmup: int = WARMUP):
        self.delta = delta
        self.warmup = warmup
        self.mean = {s: stats.Mean() for s in STEADY_STATES}
        self.adwin = {s: drift.ADWIN(delta=delta) for s in STEADY_STATES}
        self.drift_events: list[DriftEvent] = []
        self.alerts: list[ThresholdAlert] = []
        self.residuals: deque[dict] = deque(maxlen=10_000)    # bounded for long live sessions
        self.readings = 0
        self.missing = 0
        self._out_of_limit = 0

    def process(self, reading: dict) -> tuple[DriftEvent | None, ThresholdAlert | None]:
        """Apply the threshold rule, then test, detect, and train on one reading."""
        self.readings += 1
        state, value = reading["state"], reading.get("T")
        if value is None or pd.isna(value):
            self.missing += 1    # a data quality problem: nothing to test or to learn
            return None, None

        batch, time = reading["batch_id"], reading["timestamp"]

        alert = None
        outside = state == "Hold" and abs(value - HOLD_SETPOINT) > HOLD_LIMIT
        self._out_of_limit = self._out_of_limit + 1 if outside else 0
        if self._out_of_limit == HOLD_PERSISTENCE:
            alert = ThresholdAlert(batch, state, time, value)
            self.alerts.append(alert)

        event = None
        if state in STEADY_STATES:
            if self.mean[state].n > self.warmup:
                residual = value - self.mean[state].get()          # test
                self.adwin[state].update(residual)                 # detect
                if self.adwin[state].drift_detected:
                    event = DriftEvent(batch, state, time, delta=self.delta)
                    self.drift_events.append(event)
                self.residuals.append({"reading": self.readings, "state": state, "residual": residual,
                                       "drift": event is not None})
            self.mean[state].update(value)                         # then train
        return event, alert

    @property
    def drifted_states(self) -> set[str]:
        return {event.state for event in self.drift_events}

    def diagnosis(self) -> str:
        """Where drift appears is the diagnosis."""
        drifted = self.drifted_states
        if drifted == set(STEADY_STATES):
            return "Sensor fault: drift in every steady state"
        if len(drifted) == 1:
            return f"Process fault (provisional): drift only in {next(iter(drifted))}"
        if drifted:
            return f"Inconclusive: drift in {' and '.join(sorted(drifted))}; keep observing"
        if self.missing:
            return f"Data quality: {self.missing} missing readings, no drift"
        return "No drift: normal operation or a coverage gap"

    def state_summary(self) -> pd.DataFrame:
        """One row per steady state: what the monitor has learned and detected."""
        return pd.DataFrame([{
            "State": s,
            "Readings": int(self.mean[s].n),
            "Baseline T (degC)": round(self.mean[s].get(), 2) if self.mean[s].n else None,
            "Detector": "active" if self.mean[s].n > self.warmup else "warm-up",
            "Drift events": sum(e.state == s for e in self.drift_events),
        } for s in STEADY_STATES])


def run_replay(nominal: list[dict], faulty: list[dict], n_nominal: int = 10, n_faulty: int = 10,
               delta: float = DELTA) -> tuple[Monitor, dict]:
    """Test harness: n_nominal nominal batches followed by n_faulty batches of a scenario.

    Offsets in the result are counted in readings after the onset of the fault.
    """
    monitor = Monitor(delta=delta)
    onset = len(nominal) * n_nominal
    first_drift, first_alert = {}, None
    false_events = 0
    batches = [nominal] * n_nominal + [faulty] * n_faulty
    position = 0
    for number, batch in enumerate(batches, start=1):
        for reading in batch:
            # /replay repeats one batch_id, so the batches are numbered here.
            event, alert = monitor.process({**reading, "batch_id": f"R-{number:02d}"})
            if event is not None:
                if position < onset:
                    false_events += 1
                else:
                    first_drift.setdefault(event.state, position - onset)
            if alert is not None and position >= onset and first_alert is None:
                first_alert = position - onset
            position += 1
    return monitor, {
        "false_events": false_events,
        "first_drift": first_drift,
        "first_alert": first_alert,
        "batch_length": len(faulty),
    }
