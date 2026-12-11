"""Seeded generation of labelled batches.

The course simulator (synth_sensors.py, copied unchanged) produces healthy batches that
differ in duration, temperatures and noise. One fault of random severity is then injected,
so that the classes overlap as they would on a real line.
"""
import numpy as np
import pandas as pd

from . import synth_sensors as sim

PROBE_OFFSET_SD = 0.25   # degC, calibration tolerance of the probe, constant within a batch
PROBE_NOISE_SD = 0.15    # degC, reading noise
LABELS = ("nominal", "slow_heatup", "hold_undershoot", "sensor_dropout", "sensor_drift")
DATA_SEED = 2026


def inject_fault(batch: pd.DataFrame, label: str, rng: np.random.Generator) -> pd.DataFrame:
    df = batch.copy()
    if label == "slow_heatup":
        mask = df["state"].eq("HeatUp")
        df.loc[mask, "T"] = np.linspace(df.loc[mask, "T"].iloc[0], rng.uniform(66.0, 71.2), mask.sum())
    elif label == "hold_undershoot":
        df.loc[df["state"].eq("Hold"), "T"] -= rng.uniform(0.5, 3.5)
    elif label == "sensor_dropout":
        heated = df.index[df["state"].isin(["HeatUp", "Hold"])]
        lost = rng.choice(heated, size=max(1, int(len(heated) * rng.uniform(0.02, 0.15))), replace=False)
        df.loc[lost, ["T", "pH"]] = np.nan
    elif label == "sensor_drift":
        df["T"] += np.linspace(0.0, rng.uniform(0.5, 3.5), len(df))
    elif label != "nominal":
        raise ValueError(f"unknown label: {label}")
    df["dTdt"] = df["T"].diff().fillna(0.0) / sim.DT
    return df


def healthy_batch(batch_id: str = "B-00000") -> pd.DataFrame:
    return sim.simulate_batch(batch_id)[0]


def add_probe_error(df: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """Calibration offset and reading noise that every real probe adds."""
    df["T"] += rng.normal(0, PROBE_OFFSET_SD) + rng.normal(0, PROBE_NOISE_SD, len(df))
    df["dTdt"] = df["T"].diff().fillna(0.0) / sim.DT
    return df


def make_batches(n: int, seed: int = DATA_SEED) -> list[tuple[pd.DataFrame, str]]:
    """Return n (readings, label) pairs. The same n and seed give the same data."""
    sim.rng = np.random.default_rng(seed)
    rng = np.random.default_rng(seed + 1)
    batches = []
    for i in range(n):
        healthy = healthy_batch(f"B-{i:05d}")
        label = LABELS[int(rng.integers(len(LABELS)))]
        batches.append((add_probe_error(inject_fault(healthy, label, rng), rng), label))
    return batches
