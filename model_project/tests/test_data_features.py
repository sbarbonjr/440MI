import numpy as np
import pytest

from batchguard.baseline import rule_label
from batchguard.data import LABELS, make_batches
from batchguard.features import FEATURES, batch_features


def test_same_seed_gives_same_data():
    a, b = make_batches(5, seed=3), make_batches(5, seed=3)
    assert [label for _, label in a] == [label for _, label in b]
    for (x, _), (y, _) in zip(a, b):
        assert x.equals(y)


def test_features_are_complete_and_finite():
    for batch, label in make_batches(40, seed=11):
        features = batch_features(batch)
        assert label in LABELS
        assert tuple(features) == FEATURES
        assert all(np.isfinite(v) for v in features.values())


def test_incomplete_batch_is_rejected():
    batch, _ = make_batches(1)[0]
    with pytest.raises(ValueError, match="missing states: Hold"):
        batch_features(batch[batch["state"] != "Hold"])


def test_missing_values_are_not_treated_as_normal():
    assert rule_label({"missing_T_fraction": 0.01}) == "sensor_dropout"
