import json

import pytest

from batchguard.data import make_batches
from batchguard.monitor import drift_report, read_log
from batchguard.registry import load_production
from batchguard.serve import create_app
from batchguard.train import main


@pytest.fixture(scope="module")
def trained(tmp_path_factory):
    root = tmp_path_factory.mktemp("models")
    main(root=root)
    return load_production(root)


def as_json(batch):
    return json.loads(batch.to_json(orient="records"))


def test_predict_returns_label_version_and_logs(trained, tmp_path):
    log = tmp_path / "p.jsonl"
    client = create_app(*trained, log_path=log).test_client()
    batch, _ = make_batches(1, seed=5)[0]
    response = client.post("/predict", json={"readings": as_json(batch)})
    assert response.status_code == 200
    assert response.json["model_version"] == trained[1]["version"]
    assert response.json["latency_ms"] < 200
    assert len(read_log(log)) == 1


@pytest.mark.parametrize("body,status", [
    ({}, 400), ({"readings": []}, 400), ([1, 2], 400),
    ({"readings": [{"state": "Hold", "T": 72, "P": 1.2}]}, 422),
])
def test_predict_rejects_bad_input(trained, tmp_path, body, status):
    client = create_app(*trained, log_path=tmp_path / "p.jsonl").test_client()
    assert client.post("/predict", json=body).status_code == status


def test_drift_detects_a_biased_probe(trained, tmp_path):
    reference = trained[1]["reference"]

    def score(offset):
        log = tmp_path / f"{offset}.jsonl"
        client = create_app(*trained, log_path=log).test_client()
        for batch, _ in make_batches(150, seed=99):
            batch["T"] += offset
            client.post("/predict", json={"readings": as_json(batch)})
        return drift_report(reference, read_log(log))

    assert score(0.0)["status"] == "stable"
    assert score(1.5)["status"] == "drift"
