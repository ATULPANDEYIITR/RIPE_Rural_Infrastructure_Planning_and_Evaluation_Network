# RIPE Delivery Plan

## Product direction

RIPE (Rural Infrastructure Planning and Evaluation Network) is a local-first planning workspace for recording rural infrastructure proposals, comparing them with a transparent multi-criteria priority model, and testing budget-constrained portfolios. It also provides a lightweight evaluation view for project status, beneficiaries, costs, and sector coverage. The initial release is deliberately self-contained and uses Python's standard library plus browser-native HTML, CSS, and JavaScript.

## Definition of done

- [ ] Preserve the original project files and the starting commit.
- [ ] Provide validated project create, read, update, and delete operations.
- [ ] Provide an explainable 0–100 priority score with published criteria and weights.
- [ ] Provide a deterministic budget-fit scenario that does not claim to be a mathematical optimum.
- [ ] Provide summary metrics and evaluation views for the project portfolio.
- [ ] Persist data safely with atomic writes and handle missing/corrupt data predictably.
- [ ] Expose a documented HTTP API with request limits, safe static routing, and security headers.
- [ ] Deliver a responsive, keyboard-accessible dashboard with clear empty, loading, success, and error states.
- [ ] Include automated unit and HTTP integration tests, plus C++17 build verification for the retained native scoring utility.
- [ ] Add repeatable CI and container deployment files without adding paid services or runtime dependencies.
- [ ] Update README, CHANGELOG, `.env.example`, `.gitignore`, and progress documentation.
- [ ] Validate a fresh checkout workflow to the extent the execution environment allows.
- [ ] Record deployment and access limitations honestly; do not expose an unauthenticated service publicly.

## Prioritized milestones

1. **Foundation and data model** — settings, project validation, scoring, persistence, and the HTTP API.
2. **Product interface** — dashboard, portfolio management, methodology explanation, and budget simulator.
3. **Quality and operations** — automated tests, C++ CLI parity, CI, Docker configuration, and security defaults.
4. **Documentation and release readiness** — setup, API, architecture, operations, troubleshooting, changelog, and final verification.

## Decisions and constraints

- The app binds to `127.0.0.1` by default. Non-loopback binding requires an explicit environment override and should be used only behind an authenticated trusted gateway.
- The budget simulator uses a deterministic score-per-cost greedy heuristic. It is a planning aid, not an optimal knapsack solver or an approval recommendation.
- Scores are decision-support indicators. They do not replace field verification, statutory approvals, engineering surveys, procurement rules, environmental review, or community consultation.
- The initial release does not include accounts, roles, multi-tenant access, map tiles, external geocoding, cloud storage, or paid integrations.
- The GitHub connection supports branch creation and commit/ref updates but does not expose tag creation. A backup branch will preserve the exact starting commit; no tag will be claimed unless it can be created and verified.
