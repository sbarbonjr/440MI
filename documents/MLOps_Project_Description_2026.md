---
title: "Project and Exam Description, 2026"
subtitle: "440MI Data-driven Systems Engineering / 305SM Machine Learning Operations"
author: "Prof. Sylvio Barbon Junior, University of Trieste"
geometry: margin=2.2cm
---

# 1. The project

Build a data-driven system with a **machine learning kernel**, online or batch (for example recommendation, prediction, classification or forecasting). The evaluation looks at the whole system: requirements, data, model, interface, delivery, monitoring and the way you managed them.

**Teams.** Up to five students, three suggested. Each student has a distinct role: Project Manager, Data Scientist(s), Developer(s). Every member must be able to explain the whole project, not only the part of their role.

**Individual proposals.** A student may work alone, covering all roles. The documents are the same; the scope of the system may be smaller. An individual proposal also requires a **10-question test on MLOps fundamentals** (Section 5).

**Topic.** Free choice, with data you can actually access. The pasteurization data may be used for a different problem. The problem of the model project (end-of-batch fault classification) may not be submitted.

# 2. What you deliver

1. **Document 1, System Specification Document (SSD),** structured after **IEEE Std 830-1998** (superseded by ISO/IEC/IEEE 29148:2018): *Introduction*, *Overall description*, *Specific requirements*, *Verification* and *Risk analysis*, as in the model project. It must cover: problem definition (business problem, ML formulation, KPIs); data specification (sources, flow, quality, preprocessing); functional requirements; non-functional requirements; architecture (training, validation, deployment, monitoring); risk analysis.
2. **Document 2, Project Proposal and Development Plan:** project summary (scope, objectives, relevance); deliverables (data pipeline, ML kernel, CI/CD, monitoring); milestones; Work Breakdown Structure; Gantt-style schedule or sprint plan; Definition of Done and Definition of Ready; resources and infrastructure; **tools used, including AI assistants, and what each was used for**.
3. **Document 3, Operational Governance and Versioning:** version control (branching, tagging, versioning of code, data and models); CI/CD and automation; model lifecycle governance (registry, reproducibility, experiment tracking); monitoring and maintenance (drift detection, incident response).
4. **Repository:** README with start-up instructions, dependency file, source code, tests, and **one sprint record per sprint**.
5. **Presentation** of the developed project, with a short demonstration.

Documents are submitted as PDF, with the repository link, **seven days before the exam date**.

# 3. Sprints

The number and length of the sprints depend on the project: plan as many as it needs and justify the choice in Document 2. The six below are **only an example**.

| Sprint | Focus | Evidence at the end |
|---|---|---|
| 1 | Discovery and specification | SSD draft, backlog, repository |
| 2 | Data pipeline | Reproducible dataset, data checks |
| 3 | Baseline and first model | Comparison on held-out data |
| 4 | Evaluation and governance | Registry, quality gate, promotion decision |
| 5 | Serving and delivery | API or application, tests, CI, container |
| 6 | Monitoring and release | Drift check, rollback, final documents |

A sprint record has one page: goal, selected backlog items with owner, what was done (with a link to the evidence), review, retrospective, and decisions taken. A plan that changed and says why is worth more than a plan that appears to have been followed exactly.

# 4. Evaluation (30 points, individual grade)

| Component | Points | Graded |
|---|---|---|
| Document 1, SSD | 4 | team |
| Document 2, Proposal and Plan | 4 | team |
| Document 3, Governance and Versioning | 4 | team |
| Working system, repository and sprint records | 8 | team |
| Individual oral discussion and presentation | 10 | individual |

**Oral discussion.** The instructor draws **one of the three documents at random**. You must show that you understand its content, know the decisions of the team, are familiar with the technical and methodological approaches, and can justify choices and alternatives. At least **6 of the 10 oral points** are required to pass. The final grade is the sum; 18 is needed to pass, and *cum laude* is reserved for full marks with an outstanding discussion.

## What the points mean

| Criterion | Full marks | Partial | Insufficient |
|---|---|---|---|
| Problem and KPIs (D1) | Specific user and decision; KPIs with numeric targets | Targets missing or not measurable | Only a topic |
| Requirements and risks (D1) | Testable, traced to a test; risks with responses | Vague statements; generic risks | Missing |
| Plan (D2) | WBS of reviewable outputs; DoR and DoD in use | Activity labels; DoD not applied | No plan |
| Governance (D3) | Code, data and model versions linked; gate and rollback shown | Described but not demonstrated | Missing |
| System (repository) | Runs from the README; beats a baseline or explains why not; tests pass | Runs with manual fixes; no baseline | Does not run |
| Sprint records | One record per planned sprint, with evidence and decisions | Records without evidence | Written at the end, or missing |
| Oral | Justifies choices and limits across the whole project | Describes own part only | Cannot explain the document |

# 5. MLOps fundamentals test (individual proposals only)

Ten multiple-choice questions, 20 minutes, closed book, taken on the day of the oral discussion. Topics: ML lifecycle; versioning of code, data and models; experiment tracking and registry; testing and CI/CD; deployment and containers; monitoring and drift; retraining and rollback. **At least 6 correct answers are required to pass the exam.** The test adds no points.

# 6. Rules

- State in Document 2 which tools, including AI assistants, you used and for what. You are responsible for every line and every claim.
- Report results as measured. A target that was not met, with an analysis, is acceptable; an invented result is not.
- Label synthetic data as synthetic. Do not publish personal data or credentials.

# 7. Model project

The folder `model_project/` of the course repository contains a complete worked example, *BatchGuard*: the three documents, six sprint records and running code. Its sprint history is **simulated for teaching**; its metrics come from running the code. Use its structure, not its content.

# 8. Course vocabulary

The terms below are the ones used in the class slides. Use them with these meanings in your documents and in the oral discussion. The number is the class that introduces the term; † marks a definition added here.

## Problem and requirements (Document 1)

| Term | Meaning | Class |
|-------|---------------------------------|---|
| Stakeholder | anyone who needs, uses, or is affected by the system. | 22 |
| Requirement | a service the system shall provide, or a constraint on it, that can be checked. | 22 |
| Functional requirement | what the system does. | 20 |
| Non-functional requirement | how well it does it. | 20 |
| Domain requirement | a rule that comes from the field the system works in, not from a user's wish. | 22 |
| Testable | an observable result can show that the statement passes or fails. | 22 |
| Acceptance criterion | a measurable condition that tells us a requirement is met. | 20 |
| Verification | checking that the system meets its requirements. | 22 |
| Validation | checking that we built the right thing (verification: that we built it right). | 20 |
| Traceability | following a decision back to its sources. | 20 |
| Assumption | a statement taken as true until it is confirmed. | 26 |
| Scope | what the system will do, and what it will not. | 22 |
| KPI | a measurable indicator of a goal. | 20 |
| SRS | Software Requirements Specification, the document that lists a system's requirements. | 22 |
| SSD | System Specification Document: the problem, the requirements and the architecture. | 34 |

## Planning and process (Document 2, sprints)

| Term | Meaning | Class |
|-------|---------------------------------|---|
| MVP | minimum viable product: the smallest release that delivers value and can be validated. | 26 |
| Vertical slice | a thin piece of functionality that cuts through every layer, from input to output. | 25 |
| Increment | a usable piece of the system delivered early. | 23 |
| Milestone | a checkpoint with a defined decision and a defined deliverable. | 26 |
| Backlog | an ordered list of the work still to do. | 23 |
| User story | one sentence stating a need as role, goal, and benefit. | 22 |
| Priority | the order in which requirements matter when time is short. | 22 |
| MoSCoW | a priority scale: must, should, could, and will not have this time. | 28 |
| Sprint | a fixed-length cycle, usually one to four weeks, that ends with a usable increment. | 25 |
| Sprint goal | the single outcome the sprint is meant to achieve. | 25 |
| Sprint review | a session where the team shows the increment and stakeholders react. | 25 |
| Retrospective | a team-only session that inspects the way of working. | 25 |
| Sprint record | one page: goal, items, evidence, review, retrospective, decisions. | 34 |
| Definition of Ready | an entry checklist an item must pass before a sprint may start it. | 25 |
| Definition of done | a shared checklist an increment must meet to count as finished. | 23 |
| Kanban board | a board whose columns are workflow stages and whose cards are work items. | 25 |
| WIP limit | a cap on how many items may sit in one column at once. | 25 |
| Change request | a formal proposal to change an approved requirement. | 23 |
| Impact analysis | finding everything a proposed change touches before approving it. | 22 |
| Technical debt | the future cost of shortcuts taken now. | 25 |

## Data, model and evaluation

| Term | Meaning | Class |
|-------|---------------------------------|---|
| ML kernel | the learned component of a system, online or batch. | 34 |
| Feature | an input variable. | 20 |
| Label | the true outcome of a case, e.g. fraud or not. | 20 |
| Held-out data | examples kept out of training and used only to evaluate. | 20 |
| Data leakage | information from the test data reaching training, which inflates the score. | 22 |
| Data validation | automatic checks on schema, ranges, and gaps of incoming data. | 25 |
| Macro-F1 | F1 computed for each category, then averaged with equal weight. | 22 |
| Threshold | probability above which we decide "fraud". | 20 |
| Online learning | updating a model one observation at a time, as the data arrive. | 29 |
| Prequential evaluation | test-then-train: each observation first tests the model and only then updates it. | 29 |

## Governance and versioning (Document 3)

| Term | Meaning | Class |
|-------|---------------------------------|---|
| Governance | rules, reviews, and approvals that control change. | 23 |
| Seed | a number that makes randomness repeatable. | 20 |
| Reproducibility | rebuilding a result from the same code, data, and configuration. | 27 |
| Lineage | the recorded origin of a data set or model and every step that produced it. | 27 |
| Experiment tracking | a record of each training run. | 20 |
| Model version | which artifact produced a response. | 20 |
| Model registry | a catalog of versioned models, with promotion rules. | 20 |
| Quality gate | limits a model must meet before it may reach production. | 34 |
| Rollback | going back to the previous version. | 20 |
| Audit trail | a record that lets a third person reconstruct what happened and why. | 27 |
| Candidate model | a newly trained model that has not yet been approved to replace the one in use. | 27 |
| Champion | the model in use, which candidates must beat. | 27 |
| Challenger | a candidate model under evaluation against the champion. | 27 |
| Branch | an independent line of work in Git, merged back when ready. † | 17 |
| Tag | a fixed name for one commit, used to mark a release. † | 17 |

## Delivery

| Term | Meaning | Class |
|-------|---------------------------------|---|
| Serving | making a trained model answer requests. | 20 |
| API | the set of operations a service offers. | 20 |
| Endpoint | one address of a service: method plus path, e.g. POST /predict. | 20 |
| Schema | the declared structure of data: names, types, order. | 20 |
| Unit test | checks one small piece. | 20 |
| Integration test | checks parts working together. | 20 |
| Contract test | checks that a service still honors its API. | 20 |
| Container | a packaged, isolated runtime that carries code together with its dependencies. | 27 |
| Pipeline | the automated sequence of stages a change passes through. | 25 |
| Continuous integration | merging often, with every merge built and tested automatically. | 25 |
| Continuous delivery | every passing build is releasable; a person decides when to ship. | 25 |
| CI/CD | automatic build, test, and release. | 20 |
| Training-serving skew | a mismatch between how data looks in training and in production. | 27 |
| Secret | a credential kept out of code and logs. | 27 |
| MLOps | DevOps plus the model lifecycle: data, training, evaluation, registry, monitoring. | 20 |

## Monitoring and maintenance

| Term | Meaning | Class |
|-------|---------------------------------|---|
| Monitoring | watching a running system and its data. | 20 |
| Observability | the ability to tell what a running system is doing from its metrics, logs, and alerts. | 27 |
| Latency (p95) | time from request to response; p95 means 95% of requests are faster. | 20 |
| Throughput | the number of requests or samples processed per unit of time. | 33 |
| Silent failure | a wrong answer that looks fine. | 20 |
| Data drift | a change of the input distribution $P(\mathbf{x})$ (virtual drift, Class 29). | 33 |
| Concept drift | a change over time of the data-generating process. | 29 |
| PSI | population stability index: a divergence between a reference and a current histogram. | 33 |
| Proxy metric | an observable quantity used in place of a metric whose ground truth arrives late. | 33 |
| Label latency | the time between a prediction and the arrival of its true label. | 29 |
| Retraining | fitting the model again on newer data. | 20 |
| Continuous training (CT) | retraining a model as a repeatable, automatable job instead of a manual ritual. | 27 |
| Shadow mode | the challenger receives live inputs and predicts, but its predictions are not used. | 33 |
| Alert fatigue | the loss of attention caused by too many alerts, most of them irrelevant. | 33 |
