# Sprint 4: Evaluation and governance

*Simulated record for teaching.*

**Goal.** Only an acceptable model can reach production.

| Item | Owner | Points | Status |
|---|---|---|---|
| File registry with version history | Dev | 5 | done |
| Quality gate in the training script | Dev, DS | 3 | done |
| Decision threshold chosen on validation data | DS | 3 | done |
| Rollback | Dev | 2 | done |

**Evidence.** `registry.py`, `model.py`, `tests/test_registry.py`, `tests/test_quality_gate.py`.

**Review.** The gate rejected v001. With a threshold on the nominal class, the random forest met all limits and was promoted as v002: false alarms 0.038, process-fault recall 0.984.

**Retrospective.** Keep: a gate that can say no. Change: freeze the test set before the first candidate; we saw the v001 test result before changing the method.

**Decisions.** Promote v002. Record the evaluation caveat in Document 3. Accept the drift weakness and cover it with monitoring.
