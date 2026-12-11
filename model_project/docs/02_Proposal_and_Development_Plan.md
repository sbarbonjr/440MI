---
title: "BatchGuard: Project Proposal and Development Plan"
subtitle: "Document 2. Model project, version 1.1"
geometry: margin=2.2cm
---

# 1. Project summary

**Scope.** End-of-batch classification of pasteurization batches, delivered as an API with a small operator view, with a model registry and drift monitoring.

**Objectives (SMART).** By the end of Sprint 4, a model that meets the three quality KPIs of the SSD on held-out batches; by the end of Sprint 6, served from a container, with a drift report and a tested rollback.

**Relevance.** Operators get a second opinion on every batch; maintenance gets an early sign of a probe losing calibration; the team can say which model produced any past decision.

**Team (simulated).** Project Manager, Data Scientist, Developer.

# 2. Deliverables

| Deliverable | Artifact |
|---|---|
| Data pipeline | `data.py`, `features.py`, data hash in the registry |
| ML kernel | `baseline.py`, `train.py`, `model.py` |
| CI/CD | `.github/workflows/ci.yml`, `Dockerfile`, tests |
| Monitoring | `monitor.py`, prediction log |
| Interface | `serve.py`, `dashboard.py` |

# 3. Milestones, each one a decision

| Milestone | Sprint | Decision | Stop or redirect if |
|---|---|---|---|
| M1 Proposal approved | 1 | Is the problem bounded and testable? | KPIs cannot be measured |
| M2 Data pipeline | 2 | Are the data usable? | Classes trivially separable or indistinguishable |
| M3 Baseline and model | 3 | Does ML add value? | No improvement over rules |
| M4 Model approved | 4 | May it reach production? | Any gate limit violated |
| M5 Service delivered | 5 | Can others run it? | Does not start from the README |
| M6 Release | 6 | Can we operate it? | No way to detect drift or roll back |

# 4. Work Breakdown Structure

1. **Management:** backlog, sprint records, risk register.
2. **Data:** 2.1 batch generator; 2.2 fault injection; 2.3 validation; 2.4 features.
3. **Model:** 3.1 rule baseline; 3.2 candidates; 3.3 evaluation; 3.4 threshold; 3.5 registry and gate.
4. **Product:** 4.1 API; 4.2 dashboard; 4.3 container; 4.4 CI.
5. **Operations:** 5.1 prediction log; 5.2 drift report; 5.3 rollback; 5.4 incident procedure.
6. **Documentation:** SSD, plan, governance, README.

# 5. Sprint plan (two weeks each)

| Work | S1 | S2 | S3 | S4 | S5 | S6 |
|---|---|---|---|---|---|---|
| Specification | ### | # | | # | | # |
| Data pipeline | | ### | # | | | |
| Model | | | ### | ### | | |
| API, dashboard, CI | | | | | ### | # |
| Monitoring, operations | | | | | | ### |

`###` main work of the sprint, `#` follow-up. Dependencies: features before models; gate before serving; prediction log before drift report.

# 6. Definition of Ready and Definition of Done

**Ready:** the item has a one-sentence outcome, an acceptance criterion, an owner, and its data or dependency is available.

**Done:** merged through a reviewed pull request; tests pass; runs from the README; documents updated if behaviour changed.

# 7. Resources and infrastructure

Python 3.11 or 3.12, scikit-learn, pandas, Flask, Streamlit, pytest; a Git repository with GitHub Actions; Docker. A laptop is enough: training takes less than a minute. No paid service is required.
