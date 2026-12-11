"""A classifier that reports a fault only when it is confident the batch is not nominal."""
import numpy as np


class NominalThreshold:
    """Predict 'nominal' when P(nominal) >= threshold, otherwise the most probable fault."""

    def __init__(self, estimator, threshold: float):
        self.estimator = estimator
        self.threshold = threshold

    @property
    def classes_(self):
        return self.estimator.classes_

    def predict_proba(self, X):
        return self.estimator.predict_proba(X)

    def predict(self, X):
        proba = self.predict_proba(X)
        classes = np.asarray(self.classes_)
        nominal = int(np.where(classes == "nominal")[0][0])
        faults = proba.copy()
        faults[:, nominal] = -1.0
        labels = classes[faults.argmax(axis=1)]
        labels[proba[:, nominal] >= self.threshold] = "nominal"
        return labels
