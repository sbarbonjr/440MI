# BatchGuard: model project for 440MI / 305SM

A complete example of what a project submission contains, on the course pasteurization case. At the end of each batch it says whether the batch looks **nominal** or shows one of four faults: slow heat-up, hold undershoot, sensor dropout, sensor drift.

> **Teaching example.** The team, the sprint history and the meetings are simulated. The code runs, and every metric in the documents was produced by it on seeded synthetic data. This problem may not be submitted as a student project.

## What is here

| Path | Content |
|---|---|
| `docs/01_System_Specification.md` | Document 1, SSD |
| `docs/02_Proposal_and_Development_Plan.md` | Document 2 |
| `docs/03_Governance_and_Versioning.md` | Document 3 |
| `sprints/` | Six sprint records |
| `src/batchguard/` | Data, features, baseline, training, registry, API, monitoring |
| `dashboard.py` | Streamlit view |
| `tests/` | Tests, including the quality gate |
| `Dockerfile`, `.github/workflows/ci.yml` | Delivery |

## Run it

From this folder, with Python 3.11 or 3.12:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH=src

pytest -q                                    # tests
python -m batchguard.train --no-threshold    # v001: rejected by the gate (exit code 1)
python -m batchguard.train                   # v002: promoted
python -m batchguard.serve                   # API on http://127.0.0.1:8002
streamlit run dashboard.py                   # operator view
python -m batchguard.monitor                 # drift report on logged predictions
python -m batchguard.registry rollback       # needs two promoted versions
```

Score a batch while the API is running:

```bash
python - <<'EOF'
import json, urllib.request
from batchguard.data import make_batches
batch, truth = make_batches(1, seed=5)[0]
body = json.dumps({"readings": json.loads(batch.to_json(orient="records"))}).encode()
request = urllib.request.Request("http://127.0.0.1:8002/predict", body,
                                 {"Content-Type": "application/json"})
print(truth, urllib.request.urlopen(request).read().decode())
EOF
```

`src/batchguard/synth_sensors.py` is an unchanged copy of the course simulator, so that this folder can be used as a repository of its own.
