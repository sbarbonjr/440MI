# Sprint 2: Data pipeline

*Simulated record for teaching.*

**Goal.** A reproducible, labelled dataset of batches.

| Item | Owner | Points | Status |
|---|---|---|---|
| Seeded batch generator | Dev | 3 | done |
| Fault injection with random severity | DS | 5 | done |
| Batch validation | Dev | 3 | done |
| Ten features, shared by training and serving | DS | 5 | done |

**Evidence.** `data.py`, `features.py`, `tests/test_data_features.py`.

**Review.** With the clean simulator every candidate scored 1.0. That is a defect of the data, not a success.

**Retrospective.** Keep: being suspicious of perfect results. Change: look at the data before the metrics.

**Decisions.** Add probe calibration offset and noise, and weaker faults. The M2 criterion "not trivially separable" is met after the change.
