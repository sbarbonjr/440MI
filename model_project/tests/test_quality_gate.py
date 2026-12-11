from batchguard import registry
from batchguard.monitor import drift_report, read_log
from batchguard.train import main, passes_gate


def test_gate_blocks_a_model_that_does_not_beat_the_baseline():
    good = {"macro_f1": 0.9, "process_fault_recall": 0.99, "false_alarm_rate": 0.01}
    assert not passes_gate(good, {"macro_f1": 0.95})
    assert passes_gate(good, {"macro_f1": 0.80})


def test_full_training_passes_the_gate(tmp_path):
    result = main(root=tmp_path)
    assert result["promoted"], result
    assert registry.production_version(tmp_path) == result["version"]


def test_drift_needs_enough_batches():
    assert drift_report({}, [])["status"] == "not_enough_data"
    assert read_log(path=registry.ROOT / "does-not-exist") == []
