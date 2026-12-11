---
title: "BatchGuard: Operational Governance and Versioning"
subtitle: "Document 3. Model project, version 1.1"
geometry: margin=2.2cm
---

# 1. Version control

**Branching.** `main` is always releasable. Each backlog item has a short-lived branch `feature/<item>`, merged by pull request with one review and passing checks.

**Tagging.** Releases are tagged `vMAJOR.MINOR.PATCH`: major for a change of the API contract, minor for a new feature or a new production model, patch for a fix.

**What is versioned, and how**

| Item | Version | Where |
|---|---|---|
| Code | Git commit and tag | repository |
| Data | seed, batch count, SHA-256 of the feature table | `metadata.json` |
| Model | `v001`, `v002`, ... never overwritten | `models/` |
| Environment | `requirements.txt`; Python and scikit-learn versions | repository, `metadata.json` |
| Production pointer | history of promotions | `models/registry.json` |

Model binaries are not committed to Git: they are rebuilt from code and seed, and kept as a CI artifact.

# 2. CI/CD and automation

The workflow `ci.yml` runs on every push and pull request: install, `pytest`, train, upload the registry, build the container. Training exits with an error if the gate fails, which stops the pipeline. The container build trains again, so an image cannot hold an unapproved model. **Status of this example:** tests and training run locally; the workflow and the container build have not been executed.

# 3. Model lifecycle governance

**Quality gate**, on the test batches: process-fault recall at least 0.95; false alarm rate at most 0.05; macro F1 at least 0.85 and above the rule baseline.

**Experiment tracking.** Each run stores the validation results of all candidates, the chosen algorithm and threshold, test and baseline metrics, and the confusion matrix. A team may use Weights and Biases or MLflow instead; the information is what matters.

**Registry history** (synthetic data, seed 2026)

| Version | Candidate | Macro F1 | Process-fault recall | False alarms | Decision |
|---|---|---|---|---|---|
| rules | fixed rules | 0.838 | 0.738 | 0.000 | baseline |
| v001 | logistic regression | 0.972 | 0.992 | 0.054 | rejected: false alarms |
| v002 | random forest, nominal threshold 0.30 | 0.961 | 0.984 | 0.038 | promoted |

v002 has a slightly lower macro F1 than v001 and is the better product, because it respects the operating limit. The rules raise no false alarm but miss about one in four faults of one process class.

**Confusion matrix of v002** (rows are the truth, 600 batches)

| | nominal | slow heat-up | undershoot | dropout | drift |
|---|---|---|---|---|---|
| nominal | 125 | 0 | 1 | 0 | 4 |
| slow heat-up | 1 | 120 | 0 | 0 | 1 |
| undershoot | 1 | 0 | 123 | 0 | 0 |
| dropout | 0 | 0 | 0 | 109 | 0 |
| drift | 16 | 0 | 0 | 0 | 99 |

**Known weakness.** 16 of 115 drifting probes are labelled nominal, mostly when the bias is small compared with the normal calibration offset.

**Reproducibility.** Same commit, same libraries and same seed rebuild the dataset and the model.

**Evaluation caveat.** The threshold was chosen on validation data only, but the change was made after the test result of v001 had been seen. The test estimate of v002 may therefore be slightly optimistic; a new batch of data should confirm it.

# 4. Monitoring and maintenance

**Logged for each prediction:** time, features, label, probabilities, rule label, model version, latency.

**Drift detection.** PSI of each feature over the last 500 predictions against the training deciles; alert above 0.25; no verdict below 100 batches. In a check with 300 simulated batches, healthy input gave PSI at most 0.04 and a probe bias of 1.5 °C raised the alert on six temperature features.

**Limits.** PSI does not say whether the process or the probe changed, and without verified labels it cannot say that accuracy dropped.

**Incident response**

| Trigger | First action | Then |
|---|---|---|
| Drift alert | Maintenance checks the probe against a reference | Recalibrate; if the process really changed, collect labels and retrain |
| Operator reports wrong labels | Record batch and version; compare with the rule label | Add the case to the test data; retrain if repeated |
| New model misbehaves | `python -m batchguard.registry rollback`, restart the service | Analyse before promoting again |
| Service down | Operators return to manual review | Restart; check `/health` and logs |

**Retraining** is triggered by confirmed drift or by new verified labels, never automatically promoted: it passes the same gate, and a person approves the release.
