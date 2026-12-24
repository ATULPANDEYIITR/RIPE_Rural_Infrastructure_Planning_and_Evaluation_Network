# RIPE Delivery Plan

## Product direction

RIPE (Rural Infrastructure Planning and Evaluation Network) is a local-first planning workspace for recording rural infrastructure proposals, comparing them with a transparent multi-criteria priority model, and testing budget-constrained portfolios. It includes a portfolio overview for status, beneficiaries, estimated investment, and sector coverage. The release uses Python's standard library plus browser-native HTML, CSS, and JavaScript.

## Definition of done

- [x] Preserve the original files and starting commit on the `backup-before-agent` branch. The original starting SHA is `f49264e485f27382916211def10e25309511ace4`.
- [x] Provide validated project create, read, update, and delete operations.
- [x] Provide an explainable 0–100 priority score with published criteria and weights.
- [x] Provide a deterministic budget-fit scenario that is explicitly labelled as a greedy heuristic, not an optimum.
- [x] Provide portfolio summary metrics, sector coverage, status pipeline, and beneficiary/cost views.
- [x] Persist data using atomic writes and report missing/corrupt/unsupported data explicitly.
- [x] Expose documented HTTP API routes with request limits, allowlisted static routing, and browser security headers.
- [x] Deliver a responsive dashboard with semantic controls, labels, keyboard focus, empty/error feedback, and reduced-motion support.
- [x] Include unit and HTTP integration tests plus C++17 build and native CLI tests.
- [x] Add GitHub Actions CI and local container configuration without runtime package dependencies or paid services.
- [x] Update README, CHANGELOG, `.env.example`, `.gitignore`, and operational documentation.
- [x] Record deployment and access limitations honestly; keep the default application loopback-only and do not expose an unauthenticated public service.
- [ ] Verify the GitHub Actions workflow reaches a successful conclusion. Latest run is pending: [workflow run 3](https://github.com/ATULPANDEYIITR/RIPE_Rural_Infrastructure_Planning_and_Evaluation_Network/actions/runs/51501634203).
- [ ] Perform a true fresh GitHub clone and container image build. The execution environment cannot resolve `github.com` and has no Docker executable; reconstructed-worktree tests and configuration parsing were completed instead.
- [ ] Create a backup tag and release tag if/when a tag-creation operation is available. The connected GitHub tool set did not expose tag creation; the original commit is preserved on the backup branch.

## Delivered milestones

1. **Foundation and data model** — validated project schema, scoring, portfolio metrics, JSON persistence, environment settings, and HTTP API.
2. **Product interface** — overview dashboard, project register, search/filter/export, methodology view, and budget simulator.
3. **Quality and operations** — automated tests, matching C++17 scoring CLI, GitHub Actions workflow, Dockerfile, Compose configuration, and local-first security defaults.
4. **Documentation and release readiness** — setup instructions, API, architecture, deployment, security, changelog, plan, and progress records.

## Decisions and constraints

- The app binds to `127.0.0.1` by default. Non-loopback binding requires an explicit environment override and should be used only behind an authenticated trusted gateway.
- The budget simulator uses a deterministic score-per-cost greedy heuristic. It is a planning aid, not an optimal knapsack solver or an approval recommendation.
- Scores are decision-support indicators. They do not replace field verification, statutory approvals, engineering surveys, procurement rules, environmental review, or community consultation.
- Summed beneficiary counts can double-count people when project catchments overlap.
- The initial release does not include accounts, roles, multi-tenant access, map tiles, external geocoding, cloud storage, or paid integrations.
- The GitHub connection allows branch/file/commit/ref writes but does not expose tag creation.
- The local container engine is not installed in the execution environment; Compose and CI configuration files were parsed, but a Docker image was not built.
