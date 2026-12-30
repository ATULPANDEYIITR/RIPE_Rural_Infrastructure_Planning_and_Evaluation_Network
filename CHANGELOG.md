# Changelog

All notable changes to RIPE are documented here.

## Unreleased

### Added
- Administrative regional coverage analytics grouped by case-insensitive state and district labels.
- Regional dashboard visualization with state/district counts, investment-ranked districts, and largest-district investment share.
- Read-only `GET /api/analytics/regions` endpoint and unit/HTTP integration coverage.
- Undiscounted lifecycle-cost projections combining capital costs with annual operating costs over a selectable 1–50 year horizon.
- Read-only `GET /api/analytics/lifecycle` endpoint with query validation, UI horizon control, and tests.

### Notes
- Regional groupings do not infer coordinates, boundaries, or verified service areas.
- Beneficiary totals are project-record sums and may overlap across catchments.

## 1.0.0 — 2026-12-24

### Added
- Local-first rural infrastructure portfolio dashboard with project create, read, update, and delete workflows.
- Transparent 0–100 weighted priority scoring across urgency, service gap, equity, feasibility, resilience, sustainability, and inclusion.
- Budget scenario tool using a deterministic priority-score-per-rupee greedy heuristic, with selected and deferred project views.
- Portfolio summary, sector/status coverage, evaluation metrics, and CSV export.
- Dependency-free Python HTTP API, bounded request bodies, atomic JSON persistence, and browser security headers.
- Responsive, keyboard-accessible interface with project form validation and clear status messaging.
- Native C++17 priority scoring CLI with matching weights.
- Unit and HTTP integration tests, GitHub Actions CI, and local Docker Compose configuration.
- Architecture, API, deployment, and security documentation.

### Security and limitations
- Localhost-only binding by default; remote binding requires explicit opt-in.
- The first release is a single-user local workspace and does not include authentication or multi-tenant controls.
- Priority and budget outputs are decision-support aids, not approvals, engineering assessments, or globally optimal allocations.
