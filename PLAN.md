# RIPE Delivery Plan

## Product direction

RIPE (Rural Infrastructure Planning and Evaluation Network) is a local-first planning workspace for recording rural infrastructure proposals, comparing them with a transparent multi-criteria priority model, and testing budget-constrained portfolios. It includes a portfolio overview for status, beneficiaries, estimated investment, and sector coverage. The release uses Python's standard library plus browser-native HTML, CSS, and JavaScript.

## Definition of done

- [x] Preserve the original files and starting commit on the `backup-before-agent` branch. Original starting SHA: `f49264e485f27382916211def10e25309511ace4`.
- [x] Provide validated project create, read, update, and delete operations.
- [x] Provide an explainable 0–100 priority score with published criteria and weights.
- [x] Provide a deterministic budget-fit scenario explicitly labelled as a greedy heuristic, not an optimum.
- [x] Provide portfolio summary metrics, sector coverage, status pipeline, and beneficiary/cost views.
- [x] Persist data with atomic writes and explicitly report missing, corrupt, or unsupported data.
- [x] Expose documented HTTP API routes with request limits, allowlisted static routing, and browser security headers.
- [x] Deliver a responsive dashboard with semantic controls, labels, keyboard focus, empty/error feedback, and reduced-motion support.
- [x] Include unit and HTTP integration tests plus C++17 build and native CLI tests.
- [x] Add GitHub Actions CI and local container configuration without runtime package dependencies or paid services.
- [x] Update README, CHANGELOG, `.env.example`, `.gitignore`, and operational documentation.
- [x] Confirm successful GitHub Actions CI on source commit `fe46729e1a501b889800cf9436543f4de7862a23`: [CI run 8 — success](https://github.com/ATULPANDEYIITR/RIPE_Rural_Infrastructure_Planning_and_Evaluation_Network/actions/runs/51501887315).
- [x] Validate a fresh GitHub Actions checkout, dependency-free Python checks, browser JavaScript syntax, C++ build, and CTest on the source-under-test commit.
- [ ] Perform a full local fresh-clone README workflow. The local execution environment cannot resolve `github.com`; the clean GitHub Actions checkout and build passed, and the documented app startup/health endpoint passed in the reconstructed local worktree.
- [ ] Build and run the Docker image. Docker is not installed in the execution environment; Compose configuration was parsed, but an image was not built.
- [ ] Create backup and release tags when a tag-creation operation is available. The original commit is preserved on a backup branch; no tag is claimed.
- [ ] Deploy to an authorised host after authentication, access control, and network safeguards are provided. No hosting target or credentials were available.

## Delivered milestones

1. **Foundation and data model** — validated project schema, scoring, portfolio metrics, JSON persistence, environment settings, and HTTP API.
2. **Product interface** — overview dashboard, project register, search/filter/export, methodology view, and budget simulator.
3. **Quality and operations** — automated tests, matching C++17 scoring CLI, passing GitHub Actions workflow, Dockerfile, Compose configuration, and local-first security defaults.
4. **Documentation and release readiness** — setup instructions, API, architecture, deployment, security, changelog, plan, and progress records.

## Decisions and constraints

- The app binds to `127.0.0.1` by default. Non-loopback binding requires an explicit environment override and should be used only behind an authenticated trusted gateway.
- The budget simulator uses a deterministic score-per-cost greedy heuristic. It is a planning aid, not an optimal knapsack solver or an approval recommendation.
- Scores are decision-support indicators. They do not replace field verification, statutory approvals, engineering surveys, procurement rules, environmental review, or community consultation.
- Summed beneficiary counts can double-count people when project catchments overlap.
- The initial release does not include accounts, roles, multi-tenant access, map tiles, external geocoding, cloud storage, or paid integrations.
- The GitHub connection supports branch/file/commit/ref writes but does not expose tag creation.
- The local container engine is not installed in the execution environment; Compose configuration was parsed, but an image was not built.
