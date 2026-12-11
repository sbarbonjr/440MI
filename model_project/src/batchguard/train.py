"""Train, compare with the baseline, register, and promote only if the quality gate passes.

    python -m batchguard.train                  # candidate with the tuned decision threshold
    python -m batchguard.train --no-threshold   # the Sprint 3 candidate, for comparison
"""
import hashlib
import json
import platform
import subprocess
import sys

import numpy as np
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, recall_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from . import registry
from .baseline import rule_label
from .data import DATA_SEED, LABELS, make_batches
from .features import feature_table
from .model import NominalThreshold
from .monitor import reference_bins

N_BATCHES = 3000
MODEL_SEED = 7
PROCESS_FAULTS = ("slow_heatup", "hold_undershoot")
GATE = {"macro_f1_min": 0.85, "process_fault_recall_min": 0.95, "false_alarm_max": 0.05}
CANDIDATES = {
    "logistic_regression": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)),
    "random_forest": lambda: RandomForestClassifier(
        n_estimators=200, min_samples_leaf=3, random_state=MODEL_SEED),
}


def evaluate(y_true, y_pred) -> dict:
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    recall = recall_score(y_true, y_pred, labels=list(PROCESS_FAULTS), average=None, zero_division=0)
    nominal = y_true == "nominal"
    return {
        "macro_f1": round(float(f1_score(y_true, y_pred, labels=list(LABELS), average="macro")), 4),
        "process_fault_recall": round(float(recall.min()), 4),
        "false_alarm_rate": round(float(np.mean(y_pred[nominal] != "nominal")), 4),
    }


def passes_gate(m: dict, baseline: dict) -> bool:
    return (m["macro_f1"] >= GATE["macro_f1_min"]
            and m["process_fault_recall"] >= GATE["process_fault_recall_min"]
            and m["false_alarm_rate"] <= GATE["false_alarm_max"]
            and m["macro_f1"] > baseline["macro_f1"])


def choose_threshold(model, X, y) -> float | None:
    """Best macro F1 among the thresholds that meet both operating limits on validation data."""
    best = None
    for t in np.arange(0.05, 0.55, 0.05).round(2):
        m = evaluate(y, NominalThreshold(model, float(t)).predict(X))
        ok = (m["false_alarm_rate"] <= GATE["false_alarm_max"]
              and m["process_fault_recall"] >= GATE["process_fault_recall_min"])
        if ok and (best is None or m["macro_f1"] > best[1]):
            best = (float(t), m["macro_f1"])
    return best[0] if best else None


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def main(n: int = N_BATCHES, root=registry.ROOT, tune_threshold: bool = True) -> dict:
    X, y = feature_table(make_batches(n))
    # Split by production order: no later batch is used to predict an earlier one.
    a, b = int(0.6 * n), int(0.8 * n)
    train, valid, test = slice(0, a), slice(a, b), slice(b, n)

    experiments, thresholds = {}, {}
    for name, build in CANDIDATES.items():
        fitted = build().fit(X[train], y[train])
        thresholds[name] = choose_threshold(fitted, X[valid], y[valid]) if tune_threshold else None
        if thresholds[name] is not None:
            fitted = NominalThreshold(fitted, thresholds[name])
        experiments[name] = evaluate(y[valid], fitted.predict(X[valid]))
    # A candidate with a feasible threshold is preferred; then the best validation macro F1.
    chosen = max(experiments, key=lambda k: (thresholds[k] is not None, experiments[k]["macro_f1"]))

    model = CANDIDATES[chosen]().fit(X[train], y[train])
    threshold = thresholds[chosen]
    if threshold is not None:
        model = NominalThreshold(model, threshold)
    predicted = model.predict(X[test])
    metrics = evaluate(y[test], predicted)
    baseline = evaluate(y[test], [rule_label(row) for row in X[test].to_dict("records")])
    passed = passes_gate(metrics, baseline)

    version = registry.register(model, {
        "algorithm": chosen,
        "nominal_threshold": threshold,
        "data": {"seed": DATA_SEED, "batches": n,
                 "sha256": hashlib.sha256(X.round(6).to_csv(index=False).encode()).hexdigest()},
        "code_commit": git_commit(),
        "libraries": {"python": platform.python_version(), "scikit-learn": sklearn.__version__},
        "validation": experiments,
        "test": metrics,
        "baseline_test": baseline,
        "confusion": {"labels": list(LABELS),
                      "matrix": confusion_matrix(y[test], predicted, labels=list(LABELS)).tolist()},
        "gate": {**GATE, "passed": passed},
        "reference": reference_bins(X[train]),
    }, root)
    if passed:
        registry.promote(version, root)
    return {"version": version, "chosen": chosen,
            "nominal_threshold": threshold, "validation": experiments, "test": metrics,
            "baseline_test": baseline, "promoted": passed}


if __name__ == "__main__":
    result = main(tune_threshold="--no-threshold" not in sys.argv)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["promoted"] else 1)
