"""Input drift on the batch features, measured with the Population Stability Index (PSI)."""
import json
from pathlib import Path

import numpy as np

from .features import FEATURES

PSI_ALERT = 0.25     # common rule of thumb: above this the distribution has clearly moved
MIN_BATCHES = 100    # with fewer batches PSI is dominated by sampling noise
LOG = Path(__file__).resolve().parents[2] / "logs" / "predictions.jsonl"


def reference_bins(X) -> dict:
    """Decile edges and proportions of the training data, stored with the model."""
    ref = {}
    for name in FEATURES:
        values = X[name].to_numpy()
        edges = np.unique(np.quantile(values, np.linspace(0.1, 0.9, 9)))
        counts = np.bincount(np.searchsorted(edges, values), minlength=len(edges) + 1)
        ref[name] = {"edges": edges.tolist(), "share": (counts / len(values)).tolist()}
    return ref


def psi(reference: dict, values) -> float:
    edges = np.asarray(reference["edges"])
    counts = np.bincount(np.searchsorted(edges, np.asarray(values)), minlength=len(edges) + 1)
    actual = np.clip(counts / counts.sum(), 1e-4, None)
    expected = np.clip(np.asarray(reference["share"]), 1e-4, None)
    return float(np.sum((actual - expected) * np.log(actual / expected)))


def drift_report(reference: dict, rows: list[dict]) -> dict:
    if len(rows) < MIN_BATCHES:
        return {"status": "not_enough_data", "batches": len(rows), "required": MIN_BATCHES}
    scores = {n: round(psi(reference[n], [r[n] for r in rows]), 3) for n in FEATURES}
    drifted = sorted(n for n, s in scores.items() if s > PSI_ALERT)
    return {"status": "drift" if drifted else "stable", "batches": len(rows),
            "drifted": drifted, "psi": scores}


def read_log(path: Path = LOG, last: int = 500) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line)["features"] for line in path.read_text().splitlines()[-last:]]


if __name__ == "__main__":
    from .registry import load_production

    _, meta = load_production()
    print(json.dumps(drift_report(meta["reference"], read_log()), indent=2))
