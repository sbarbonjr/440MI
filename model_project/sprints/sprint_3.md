# Sprint 3: Baseline and first models

*Simulated record for teaching.*

**Goal.** Know whether ML is better than rules.

| Item | Owner | Points | Status |
|---|---|---|---|
| Rule baseline | DS | 2 | done |
| Split by production order | DS | 2 | done |
| Logistic regression and random forest | DS | 5 | done |
| Metrics per class and confusion matrix | DS | 3 | done |

**Evidence.** `baseline.py`, `train.py`; reproduce with `python -m batchguard.train --no-threshold`.

**Review.** Logistic regression: macro F1 0.972 against 0.838 for the rules. False alarms 0.054, above the limit of 0.05.

**Retrospective.** Keep: a baseline from the first day. Change: check the operating limits, not only F1.

**Decisions.** ML adds value (M3 passed). The candidate is not yet acceptable.
