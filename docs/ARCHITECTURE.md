# Architecture

## Runtime

RIPE is a single-process, local-first application. Python's standard-library ThreadingHTTPServer serves the browser application and a JSON API. The interface uses native HTML, CSS, and JavaScript; no runtime package manager or third-party JavaScript service is required.

Browser
  |
  | same-origin HTTP
  v
ripe.http: HTTP routes, request limits, response headers
  |                         |
  v                         v
ripe.domain              ripe.analytics       ripe.lifecycle       ripe.store
validation, scoring      regional coverage    lifecycle estimates  JSON repository
metrics, scenarios       aggregation           no discounting        process lock, atomic replace
                            |
                            v
                      data/projects.json

The C++17 ripe-score executable is a standalone scoring utility. It shares the same criterion order and weights as the Python service; the web application does not require the native executable.

## Data lifecycle

- Project writes are validated and normalized in ripe.domain before persistence.
- ripe.store serializes access within the running process and writes a complete temporary file before replacing the data file.
- A corrupt or unsupported data file produces an explicit storage error. RIPE does not silently reset user records.
- Demo records are added only when --seed-demo is specified and the store is empty. Their names and descriptions explicitly identify them as illustrative.

## Scoring model

Each criterion is rated on an integer scale from 1 to 5. The seven weights sum to 1.00: urgency 25%, service gap 20%, equity impact 15%, implementation feasibility 10%, resilience 10%, long-term sustainability 10%, and community inclusion 10%. The resulting score is Σ(rating / 5 × weight × 100).

## Budget scenario

The simulator considers proposed, planning, and approved records. It sorts eligible records by priority score divided by estimated capital cost and greedily adds records that fit in the remaining budget. This is deterministic and explainable but is not an exact knapsack solution, does not model dependencies between projects, and does not optimise multi-year cash flow or lifecycle cost. Beneficiary totals are summed from project records and may double-count people when catchments overlap.

## Deployment boundary

The default server is loopback-only. The included container listens on its internal interface but Compose publishes it only on host loopback. The first release has no authentication, roles, audit log, or tenant model; public or shared deployment requires an authenticated access layer and an independent security review.

## Regional analytics

The read-only `/api/analytics/regions` route groups project records by the normalized, case-insensitive state/district label pair. It reports administrative coverage counts and investment share for the leading districts. This is not a spatial analysis: no coordinates or administrative boundary data are available in the current project schema, and the endpoint does not infer either. Beneficiary aggregates are sums of record inputs and may overlap between projects.

## Lifecycle cost outlook

The read-only `/api/analytics/lifecycle` route adds capital costs to recurring annual operating costs over a caller-selected 1–50 year horizon (default five years). The projection is intentionally undiscounted and assumes constant annual operating costs; it does not calculate net present value or model inflation, escalation, financing, replacements, or residual value. The browser lets the user change the horizon without modifying stored project records.
