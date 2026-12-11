---
title: "BatchGuard: System Specification Document"
subtitle: "Document 1. Model project, version 1.1"
geometry: margin=2.2cm
---

Structure after IEEE Std 830-1998, *Recommended Practice for
Software Requirements Specifications*, since superseded by
ISO/IEC/IEEE 29148:2018.

| **Version** | **Sprint** | **Change** |
|:----------|:----------|:--------------------------------------------------------------------------------|
| 1.0 | 1 | Baseline: problem, KPIs, data, and first requirements. |
| 1.1 | 6 | Probe imperfection, quality gate, rollback, and drift monitoring. |

# 1. Introduction

## 1.1 Purpose

This document specifies BatchGuard, a system that classifies
a finished pasteurization batch. It is written for the
development team, testers, and the dairy stakeholders who
accept the release.

## 1.2 Scope

**Business problem.** A dairy releases each batch after a
quality operator reads the sensor trace by hand. Short or
small deviations are missed, and a miscalibrated probe is
easily mistaken for a healthy or a faulty process.

**ML formulation.** Supervised multi-class classification of
one finished batch into `nominal`, `slow_heatup`,
`hold_undershoot`, `sensor_dropout`, or `sensor_drift`.

The product returns the class, its probabilities, and the
label given by fixed rules. The quality operator decides
whether to release the batch, hold it for inspection, or
call maintenance. Out of scope: control of equipment,
certification of food safety, in-batch (real-time) alerting,
and user authentication.

## 1.3 Definitions, acronyms, and abbreviations

| **Term** | **Meaning** |
|:----------------------|:------------------------------------------------------------------------------|
| Reading | The sensor values at one simulated second. |
| Batch / state | One production cycle, and its current stage: Idle, Fill, HeatUp, Hold, Cool, Discharge. |
| Feature vector | The ten numbers that summarise one batch. |
| Baseline | The fixed rules of Section 3.5, against which a model is compared. |
| Quality gate | Limits a model must meet before it may reach production. |
| Model registry | Versioned models with their metadata and one pointer to production. |
| PSI | Population Stability Index: a divergence between a reference and a current histogram. |

## 1.4 References

1.  Course pasteurization simulator, `synth_sensors.py`.

2.  BatchGuard Project Proposal and Development Plan
    (Document 2).

3.  BatchGuard Operational Governance and Versioning
    (Document 3).

4.  IEEE Std 830-1998; ISO/IEC/IEEE 29148:2018.

## 1.5 Overview

Section 2 describes the product and its architecture.
Section 3 states the specific requirements: interfaces,
data, functional, non-functional, domain and business rules,
and operational. Section 4 covers verification and
traceability, and Section 5 the risks. The appendix links
stakeholder statements to requirements.

# 2. Overall description

## 2.1 Product perspective

BatchGuard is a self-contained service. A client sends the
readings of a finished batch and receives a recommendation.

```
batch (HTTP) -> validate -> features -> production model -> recommendation -> operator
```

The architecture has four parts:

- **Training:** `train.py` generates the data, builds the features, and
  fits two candidate algorithms.
- **Validation:** The threshold and the candidate are chosen on validation
  batches; the quality gate is applied to test batches.
- **Deployment:** The approved model is promoted in the file registry and
  served by a Flask service in a container, with a
  Streamlit view.
- **Monitoring:** Each prediction is logged; PSI compares the recent
  features with the training data.

## 2.2 Product functions

Validate a batch; compute its features; classify it; show
the rule label; log the prediction; register, gate, promote,
and roll back models; report input drift.

## 2.3 User classes and characteristics

| **User** | **Needs** | **Skills** |
|:------------------------|:--------------------------------------------------|:--------------------------|
| Quality operator | A recommendation at the end of each batch, with the rule label. | No programming. |
| Maintenance technician | An early sign that a probe is losing calibration. | Process knowledge. |
| IT / developer | Start, retrain, roll back, and recover the service. | Python and Git. |

## 2.4 Constraints

Python 3.11 or 3.12 with scikit-learn, Flask, and Streamlit;
no paid service; a laptop is sufficient; no command is sent
to production equipment.

## 2.5 Assumptions and dependencies

| **ID** | **Assumption or dependency** | **To confirm** |
|:--------|:--------------------------------------------------------------------------|:------------------|
| A-01 | The complete batch is available when it is scored. | IT |
| A-02 | A batch carries at most one fault. | Quality |
| A-03 | The fault severities and probe errors of Section 3.2 are placeholders, not plant measurements. | Maintenance |
| A-04 | Verified labels become available after inspection and can be used for retraining. | Quality |

# 3. Specific requirements

"Shall" marks a binding requirement. Priority follows
MoSCoW: **M**ust, **S**hould, **C**ould. Source names the
stakeholder or a team decision. Verification is in
Section 4.

## 3.1 External interface requirements

**IF-01 (software).** The service shall offer `GET /health`,
`GET /model`, and `POST /predict`.

**IF-02 (data).** A request to `/predict` carries a list
`readings`; each reading provides `state`, `T`, and `P`.
Sensor values may be `null`.

**IF-03 (user).** The operator view shall show the model
label, the rule label, and the temperature trace on one
page.

**Hardware interfaces.** None.

## 3.2 Data specification

**Source.** The course simulator, which produces *synthetic*
data: one reading per simulated second. A dataset of 3000
batches is generated with seed 2026.

**Faults.** One condition per batch, drawn with equal
probability and random severity: HeatUp ending between 66
and 71.2 °C; Hold temperature lower by 0.5 to
3.5 °C; 2 to 15% of heating readings lost;
temperature bias growing to between 0.5 and 3.5 °C.

**Probe imperfection.** Every batch has a calibration offset
(standard deviation 0.25 °C) and reading noise
(0.15 °C). Without them all classes were perfectly
separable, which no real line would be.

**Flow.** Generate $\rightarrow$ validate $\rightarrow$ one
feature vector per batch $\rightarrow$ split by production
order (60% training, 20% validation, 20% test) $\rightarrow$
train, select, test.

**Quality.** A batch is rejected if `state`, `T`, or `P` is
absent, a processing state is missing, or a state has no
valid temperature.

**Preprocessing.** Ten features: Idle, Hold, and Discharge
temperature means; last temperature of HeatUp and of Cool;
Hold minimum and standard deviation; HeatUp duration;
fraction of missing temperatures; mean pressure. Training
and serving call the same function.

## 3.3 Functional requirements

| **ID** | **Category** | **Requirement** | **Priority** | **Source** |
|:---------|:-----------------|:----------------------------------------------------|:------------|:----------|
| FR-01 | Data | The system shall generate the same dataset from the same seed. | M | Team |
| FR-02 | Data quality | The system shall reject an incomplete batch with a message naming the cause, and shall not treat a missing value as normal. | M | Quality |
| FR-03 | Prediction | The system shall return a label, the class probabilities, and the model version for a batch. | M | Quality |
| FR-04 | Prediction | The system shall return the fixed-rule label next to the model label. | S | Quality |
| FR-05 | Audit | The system shall log the features, result, and model version of every prediction. | M | Quality |
| FR-06 | Governance | The system shall put a model in production only if it passes the quality gate. | M | Team |
| FR-07 | Governance | The system shall return to the previous production model on request. | M | IT |
| FR-08 | Monitoring | The system shall report input drift per feature, and no verdict below 100 batches. | S | Maint. |

## 3.4 Non-functional requirements

| **ID** | **Category** | **Requirement** | **Priority** | **Source** |
|:---------|:-----------------|:----------------------------------------------------|:------------|:----------|
| NFR-01 | Performance | The 95th percentile of the scoring time shall be below 200 ms. | M | Quality |
| NFR-02 | Reproducibility | Each model shall record the data hash, seed, code commit, and library versions. | M | Team |
| NFR-03 | Reliability | A request shall be limited to 5000 readings and 2 MB. | S | IT |
| NFR-04 | Security | The service shall listen on localhost unless configured otherwise. | S | IT |
| NFR-05 | Privacy | The system shall process no personal data. | M | IT |

## 3.5 Domain and business rules

Rules of the baseline, evaluated in this order; the first
that holds gives the label, otherwise `nominal`.

| **ID** | **Condition** | **Label** |
|:---------|:-----------------------------------------------------------|:--------------------------------|
| BR-01 | Any temperature value is missing | `sensor_dropout` |
| BR-02 | Last temperature of HeatUp below 70.0 °C | `slow_heatup` |
| BR-03 | Mean Hold temperature below 71.0 °C | `hold_undershoot` |
| BR-04 | Mean Hold temperature above 73.0 °C | `sensor_drift` |

BR-05 (quality gate): on test batches, process-fault recall
$\geq 0.95$, false alarm rate $\leq 0.05$, macro F1
$\geq 0.85$ and above the baseline. BR-06: the model reports
a fault only when the probability of `nominal` is below the
threshold chosen on validation data. BR-07: the system
recommends; the operator decides.

## 3.6 Operational requirements

| **ID** | **Category** | **Requirement** | **Priority** | **Source** |
|:---------|:-----------------|:----------------------------------------------------|:------------|:----------|
| OR-01 | Start-up | A new user shall be able to train and start the service with the commands of the README. | M | IT |
| OR-02 | Configuration | Host and port shall be changeable without editing source code. | S | IT |
| OR-03 | Invalid input | An invalid request shall receive an error message and shall not stop the service. | M | IT |
| OR-04 | Recovery | The previous model shall be restorable with one command followed by a restart. | M | IT |
| OR-05 | Incident | A drift alert shall lead to a probe check before any retraining. | M | Maint. |
| OR-06 | Delivery | Every change shall be tested, trained, and built into a container automatically. | S | Team |

# 4. Verification

## 4.1 Key performance indicators

Measured on the most recent 20% of the batches (600).

| **KPI** | **Target** | **Result** | **Why** |
|:------------------------------------------|:-------------|:--------------|:-------------------------------|
| Recall of the worse of the two process faults | $\geq 0.95$ | 0.984 | A missed fault is costly. |
| False alarm rate on nominal batches | $\leq 0.05$ | 0.038 | Alarms get ignored. |
| Macro F1 (baseline: 0.838) | $\geq 0.85$ | 0.961 | Justifies the model. |
| Scoring time, 95th percentile | $< 200$ ms | about 8 ms | The operator waits. |

The scoring time was measured in process, without the
network. Document 3 states the caveats of these results.

## 4.2 Test cases

| **Test** | **Automated test or procedure** | **Acceptance criterion** |
|:--------|:------------------------------------------------------------|:--------------------------------|
| TC-01 | `\texttt{test\_\allowbreak{}same\_\allowbreak{}seed\_\allowbreak{}gives\_\allowbreak{}same\_\allowbreak{}data}`{=latex} | Identical batches and labels. |
| TC-02 | `\texttt{test\_\allowbreak{}features\_\allowbreak{}are\_\allowbreak{}complete\_\allowbreak{}and\_\allowbreak{}finite}`{=latex} | Ten finite features per batch. |
| TC-03 | `\texttt{test\_\allowbreak{}incomplete\_\allowbreak{}batch\_\allowbreak{}is\_\allowbreak{}rejected}`{=latex} | The message names the missing state. |
| TC-04 | `\texttt{test\_\allowbreak{}missing\_\allowbreak{}values\_\allowbreak{}are\_\allowbreak{}not\_\allowbreak{}treated\_\allowbreak{}as\_\allowbreak{}normal}`{=latex} | A missing value gives `sensor_dropout`. |
| TC-05 | `\texttt{test\_\allowbreak{}predict\_\allowbreak{}returns\_\allowbreak{}label\_\allowbreak{}version\_\allowbreak{}and\_\allowbreak{}logs}`{=latex} | Version returned, under 200 ms, one log line. |
| TC-06 | `\texttt{test\_\allowbreak{}predict\_\allowbreak{}rejects\_\allowbreak{}bad\_\allowbreak{}input}`{=latex} | Status 400 or 422. |
| TC-07 | `\texttt{test\_\allowbreak{}gate\_\allowbreak{}blocks\_\allowbreak{}a\_\allowbreak{}model\_\allowbreak{}that\_\allowbreak{}does\_\allowbreak{}not\_\allowbreak{}beat\_\allowbreak{}the\_\allowbreak{}baseline}`{=latex} | The model is refused. |
| TC-08 | `\texttt{test\_\allowbreak{}full\_\allowbreak{}training\_\allowbreak{}passes\_\allowbreak{}the\_\allowbreak{}gate}`{=latex} | A model is promoted. |
| TC-09 | `\texttt{test\_\allowbreak{}promote\_\allowbreak{}and\_\allowbreak{}rollback}`{=latex} | The previous model is restored. |
| TC-10 | `\texttt{test\_\allowbreak{}drift\_\allowbreak{}needs\_\allowbreak{}enough\_\allowbreak{}batches}`{=latex} | No verdict with too few batches. |
| TC-11 | `\texttt{test\_\allowbreak{}drift\_\allowbreak{}detects\_\allowbreak{}a\_\allowbreak{}biased\_\allowbreak{}probe}`{=latex} | Stable without bias; drift with 1.5 °C. |
| TC-12 | Run the CI workflow and build the container. | Both succeed. |
| TC-13 | Inspect the operator view and the code. | IF-03, NFR-02 to NFR-05, OR-01, OR-02 met. |

## 4.3 Requirements traceability matrix

| **Requirement** | **Source** | **Component** | **Evidence** | **Status** |
|:------------------------------|:------------------|:------------------------|:---------------|:-------------|
| FR-01 | Team | `data.py` | TC-01 | Passed |
| FR-02, BR-01 | Quality | `features.py` | TC-02--04 | Passed |
| FR-03, FR-05, NFR-01 | Quality | `serve.py` | TC-05 | Passed |
| OR-03 | IT | `serve.py` | TC-06 | Passed |
| FR-06, BR-05, BR-06 | Team | `train.py` | TC-07, 08 | Passed |
| FR-07, OR-04 | IT | `registry.py` | TC-09 | Passed |
| FR-08 | Maintenance | `monitor.py` | TC-10, 11 | Passed |
| OR-06 | Team | `ci.yml`, `Dockerfile` | TC-12 | Not run |
| FR-04, IF-01--03, NFR-02--05, BR-02--04, OR-01, OR-02 | Quality, IT | Service and view | TC-13 | Inspected |
| BR-07, OR-05 | Quality, Maint. | Operating procedure | Document 3 | Documented |

# 5. Risk analysis

| **Risk** | **Effect** | **Response** | **Residual** |
|:-----------------------------|:-------------------|:------------------------------------|:----------------|
| Synthetic data do not match a real line | Results do not transfer | Require validation on plant data before any use | High |
| A probe bias looks like a healthy batch | Missed `sensor_drift` | Report recall per class; monitor drift across batches | Medium: 16 of 115 missed |
| Training and serving compute different features | Silent errors | One shared, tested function | Low |
| The operator trusts the label blindly | Unsafe release | Recommendation only; probabilities and rule label shown | Medium |
| Two faults in one batch | One is hidden | Out of scope, documented (A-02) | High |

# Appendix A. From stakeholder voice to requirement

| **Voice** | **What was said** | **Became** |
|:------------------|:------------------------------------------------------|:----------------------------|
| Quality operator | "Tell me whether I can release this batch, and why you say so." | FR-03, FR-04, BR-07 |
| Quality manager | "I must know which model gave that answer." | FR-05, NFR-02 |
| Maintenance | "Warn me before a probe drifts too far." | FR-08, OR-05 |
| IT | "If a new model misbehaves, I want the old one back." | FR-07, OR-04 |
