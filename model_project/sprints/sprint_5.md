# Sprint 5: Serving and delivery

*Simulated record for teaching.*

**Goal.** Someone outside the team can run and call the system.

| Item | Owner | Points | Status |
|---|---|---|---|
| `/health`, `/model`, `/predict` | Dev | 5 | done |
| Input limits and error messages | Dev | 3 | done |
| Streamlit operator view | Dev | 3 | done |
| Container and CI workflow | Dev | 5 | written, not yet executed |

**Evidence.** `serve.py`, `dashboard.py`, `Dockerfile`, `ci.yml`, `tests/test_api_monitor.py`.

**Review.** The API and the dashboard run. The container and the workflow have not run, so by the Definition of Done the last item stays open.

**Retrospective.** Keep: error messages that name the cause. Change: set up CI in Sprint 1, not Sprint 5.

**Decisions.** Carry the open item into Sprint 6.
