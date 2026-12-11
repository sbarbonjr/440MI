# Sprint 6: Monitoring and release

*Simulated record for teaching.*

**Goal.** The team can see when the system stops being trustworthy.

| Item | Owner | Points | Status |
|---|---|---|---|
| Prediction log | Dev | 2 | done |
| PSI drift report | DS | 5 | done |
| Incident procedure | PM | 3 | done |
| Final documents | all | 3 | done |
| Run CI and container build (from Sprint 5) | Dev | 2 | **open** |

**Evidence.** `monitor.py`, `test_drift_detects_a_biased_probe`, Document 3.

**Review.** A probe bias of 1.5 °C is detected across 300 batches; healthy batches raise no alert. M6 is accepted for the code; the delivery pipeline is a known open point.

**Retrospective.** Keep: telling what is not done. Next: validate on plant data, verified labels, in-batch alerting.

**Decisions.** Release as 1.1.0 for classroom use only.
