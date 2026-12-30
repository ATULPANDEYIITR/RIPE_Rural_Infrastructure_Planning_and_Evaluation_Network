# RIPE — Rural Infrastructure Planning and Evaluation Network

RIPE is a local-first workspace for structuring rural infrastructure proposals, comparing priorities transparently, and exploring budget-constrained project portfolios. It brings project intake, sector coverage, implementation status, estimated investment, beneficiary counts, and a repeatable scoring model into one focused dashboard.

> **Decision-support boundary:** RIPE helps organise evidence and compare proposals. It is not an engineering certification, impact evaluation, statutory approval, procurement decision, or substitute for field verification and community consultation.

## Product capabilities

- **Project portfolio:** create, view, edit, and delete rural infrastructure records across roads, water, sanitation, energy, health, education, digital connectivity, irrigation, community facilities, and other sectors.
- **Transparent priority scoring:** calculate a consistent 0–100 score using seven published criteria, with weights shown in the application.
- **Budget simulator:** test an investment envelope and review which eligible proposals fit, which are deferred, the unallocated balance, and the beneficiaries represented.
- **Evaluation overview:** review portfolio cost, beneficiary totals, average priority, top proposals, sector distribution, and status pipeline.
- **Regional coverage analytics:** compare project counts and investment distribution across the entered state/district groupings, including the largest district's share of portfolio investment.
- **Lifecycle cost outlook:** project capital plus recurring annual operating costs across a selectable 1–50 year horizon, with an explicit undiscounted-cost assumption.
- **CSV export:** download the current project register for further analysis.
- **Local data ownership:** persist records to a JSON file without an external database or third-party runtime service.
- **Native scoring utility:** build a standalone C++17 command-line scorer using the same criteria and weights.

## Screens and workflow

1. **Overview** summarises portfolio metrics, the priority watchlist, sector coverage, delivery status, regional investment distribution, and lifecycle cost exposure.
2. **Project portfolio** filters and searches records, opens the project form, and exports CSV.
3. **Budget simulator** ranks eligible proposals by score per rupee and greedily fits them into the selected budget.
4. **Methodology** explains the criteria, weights, formula, and appropriate safeguards.

## Quick start

**Requirements:** Python 3.11 or newer. No third-party Python packages are required.

    python server.py

Open http://127.0.0.1:8000.

Optional first-run sample data:

    python server.py --seed-demo

The command creates clearly labelled illustrative records only when the configured data store is empty. It never overwrites existing records. Do not use demo values as verified project facts.

### Windows PowerShell

    Copy-Item .env.example .env
    py -3.11 server.py

### macOS / Linux

    cp .env.example .env
    python3 server.py

The server binds to 127.0.0.1 by default. Press Ctrl+C to stop it.

## Configuration

Copy .env.example to .env and adjust values as needed. Existing process environment variables override .env entries.

| Variable | Default | Description |
|---|---|---|
| RIPE_HOST | 127.0.0.1 | Listen address |
| RIPE_PORT | 8000 | Port between 1 and 65535 |
| RIPE_DATA_FILE | data/projects.json | Location of the JSON project store |
| RIPE_MAX_REQUEST_BYTES | 1048576 | Maximum API request body size |
| RIPE_ALLOW_REMOTE | 0 | Must be set to 1 to permit non-loopback binding |

**Security:** do not expose this first release directly to a public or shared network. It has no authentication, role-based access, or tenant isolation. Remote binding is an explicit opt-in and should only be used behind an authenticated trusted gateway and TLS-terminating reverse proxy. See SECURITY.md.

## Priority model

Every criterion is rated from 1 (low) to 5 (high). The weights sum to 100%:

| Criterion | Weight |
|---|---:|
| Urgency | 25% |
| Service gap | 20% |
| Equity impact | 15% |
| Implementation feasibility | 10% |
| Climate and disaster resilience | 10% |
| Long-term sustainability | 10% |
| Community inclusion | 10% |

The formula is:

    Priority = Σ (criterion rating / 5 × criterion weight × 100)

A high score should be backed by evidence. Record assumptions and uncertainty in the project description. The weights are an explicit starting framework, not a validated universal model; adapt them only through a documented and inclusive governance process.

## Budget simulator

The simulator considers projects in proposed, planning, and approved statuses. It sorts proposals by priority score divided by estimated capital cost, then greedily selects each proposal that fits the remaining amount. Projects marked in progress, completed, or on hold are excluded.

This is a deterministic and explainable heuristic, **not** an exact knapsack solver or a globally optimal investment plan. It does not model project dependencies, annual cash flows, operating costs over the full lifecycle, scheme eligibility, or statutory constraints. The selected-beneficiary figure is the sum of project-entered counts and may double-count people when project catchment areas overlap.

## Native C++ scoring utility

C++17 and CMake 3.20 or newer are required for the optional CLI:

    cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
    cmake --build build --parallel
    ./build/ripe-score --help
    ./build/ripe-score --score 5 4 5 3 4 4 5

On Windows, run build/ripe-score.exe from the configured build directory. Inputs must be seven integers in the range 1–5, in the published criterion order.

## Tests and quality checks

The test suite uses Python's standard library:

    python -m compileall -q ripe server.py main.py tests
    python -m unittest discover -s tests -v
    cmake -S . -B build
    cmake --build build --parallel
    ctest --test-dir build --output-on-failure

GitHub Actions runs the Python unit and HTTP integration tests, checks the browser JavaScript syntax, builds the C++17 utility, and runs CTest on pushes and pull requests to main.

## Container deployment

Docker Engine and the Compose plugin are required:

    docker compose up --build -d
    docker compose ps

Open http://127.0.0.1:8000. Compose publishes only to host loopback and retains records in the ripe-data named volume. docker compose down stops the service without deleting the data volume. See docs/DEPLOYMENT.md before changing network exposure.

## Architecture and API

- docs/ARCHITECTURE.md — runtime and data lifecycle
- docs/API.md — HTTP API and validation behavior
- docs/DEPLOYMENT.md — local run, container, backups, and restore
- SECURITY.md — security posture and reporting
- PLAN.md — delivery plan
- PROGRESS.md — work progress

Core routes include GET /api/health, GET /api/dashboard, GET /api/analytics/regions, GET /api/analytics/lifecycle, GET/POST /api/projects, GET/PUT/DELETE /api/projects/{id}, GET /api/methodology, and POST /api/scenarios. All write operations validate input and return structured errors.

## Data and limitations

The default store is data/projects.json, ignored by Git. It is plain JSON and should be protected with host permissions and appropriate backups. The application uses a process-local lock and atomic file replacement; it is intended for a single application process and a single local user, not concurrent multi-instance production workloads.

The initial release does not provide identity management, multi-user workflows, map rendering, live GIS layers, geocoding, procurement integration, scheme eligibility rules, or an independently validated impact-evaluation methodology. Beneficiary counts, estimated costs, and criterion ratings are only as reliable as the source data entered by the user.

## Changelog

See CHANGELOG.md for release history.
