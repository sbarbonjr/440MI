"""One feature vector per batch. Training and serving call the same function."""
import numpy as np
import pandas as pd

FEATURES = (
    "idle_T_mean", "heatup_T_end", "heatup_duration", "hold_T_mean", "hold_T_min",
    "hold_T_std", "cool_T_end", "discharge_T_mean", "missing_T_fraction", "P_mean",
)
REQUIRED_COLUMNS = ("state", "T", "P")
REQUIRED_STATES = ("Idle", "HeatUp", "Hold", "Cool", "Discharge")


def validate(readings: pd.DataFrame) -> None:
    """Reject a batch that cannot be scored, with a message the caller can act on."""
    missing = [c for c in REQUIRED_COLUMNS if c not in readings]
    if missing:
        raise ValueError(f"missing columns: {', '.join(missing)}")
    absent = [s for s in REQUIRED_STATES if s not in set(readings["state"])]
    if absent:
        raise ValueError(f"incomplete batch, missing states: {', '.join(absent)}")
    for state in REQUIRED_STATES:
        if readings.loc[readings["state"] == state, "T"].isna().all():
            raise ValueError(f"no valid temperature in state {state}")


def batch_features(readings: pd.DataFrame) -> dict[str, float]:
    validate(readings)
    temp = pd.to_numeric(readings["T"], errors="coerce")
    by_state = {s: temp[readings["state"] == s] for s in REQUIRED_STATES}
    return {
        "idle_T_mean": float(by_state["Idle"].mean()),
        "heatup_T_end": float(by_state["HeatUp"].dropna().iloc[-1]),
        "heatup_duration": float(len(by_state["HeatUp"])),
        "hold_T_mean": float(by_state["Hold"].mean()),
        "hold_T_min": float(by_state["Hold"].min()),
        "hold_T_std": float(np.nan_to_num(by_state["Hold"].std())),
        "cool_T_end": float(by_state["Cool"].dropna().iloc[-1]),
        "discharge_T_mean": float(by_state["Discharge"].mean()),
        "missing_T_fraction": float(temp.isna().mean()),
        "P_mean": float(pd.to_numeric(readings["P"], errors="coerce").mean()),
    }


def feature_table(batches) -> tuple[pd.DataFrame, pd.Series]:
    X = pd.DataFrame([batch_features(df) for df, _ in batches], columns=list(FEATURES))
    return X, pd.Series([label for _, label in batches], name="label")
