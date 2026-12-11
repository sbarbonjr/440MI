"""HTTP interface: score one finished batch.

    python -m batchguard.serve
"""
import json
import os
import time
from datetime import datetime, timezone

import pandas as pd
from flask import Flask, jsonify, request

from .baseline import rule_label
from .features import FEATURES, batch_features
from .monitor import LOG
from .registry import load_production

MAX_READINGS = 5000


def create_app(model=None, metadata=None, log_path=LOG) -> Flask:
    if model is None:
        model, metadata = load_production()
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

    @app.get("/health")
    def health():
        return jsonify(status="ok", model_version=metadata["version"])

    @app.get("/model")
    def model_info():
        keys = ("version", "algorithm", "nominal_threshold", "code_commit", "data", "test", "baseline_test")
        return jsonify({k: metadata.get(k) for k in keys})

    @app.post("/predict")
    def predict():
        started = time.perf_counter()
        body = request.get_json(silent=True)
        readings = body.get("readings") if isinstance(body, dict) else None
        if not isinstance(readings, list) or not 0 < len(readings) <= MAX_READINGS:
            return jsonify(error=f"'readings' must be a list of 1 to {MAX_READINGS} objects"), 400
        try:
            features = batch_features(pd.DataFrame(readings))
        except (ValueError, TypeError) as exc:
            return jsonify(error=str(exc)), 422
        X = pd.DataFrame([features], columns=list(FEATURES))
        proba = dict(zip(model.classes_, model.predict_proba(X)[0].round(4).tolist()))
        result = {
            "label": str(model.predict(X)[0]),
            "probabilities": proba,
            "rule_label": rule_label(features),
            "model_version": metadata["version"],
            "latency_ms": round(1000 * (time.perf_counter() - started), 1),
        }
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a") as log:
            log.write(json.dumps({"time": datetime.now(timezone.utc).isoformat(),
                                  "features": features, **result}) + "\n")
        return jsonify(result)

    return app


if __name__ == "__main__":
    create_app().run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", "8002")))
