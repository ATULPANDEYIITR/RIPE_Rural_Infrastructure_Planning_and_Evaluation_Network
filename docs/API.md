# HTTP API

All endpoints are same-origin and return JSON unless they serve browser assets. Write request bodies must use Content-Type: application/json. The configured request body limit defaults to 1 MiB.

| Method | Path | Purpose |
|---|---|---|
| GET | /api/health | Service health and version |
| GET | /api/methodology | Criterion labels, weights, and scoring notice |
| GET | /api/projects | Priority-ranked projects, categories, and statuses |
| POST | /api/projects | Validate and create a project; returns 201 |
| GET | /api/projects/{id} | Read one project |
| PUT | /api/projects/{id} | Validate and update a project |
| DELETE | /api/projects/{id} | Delete one project |
| GET | /api/dashboard | Portfolio counts, investment, beneficiaries, and top projects |\n| GET | /api/analytics/regions | State/district coverage, investment distribution, and regional concentration |
| POST | /api/scenarios | Build a budget scenario from a JSON body with a budget amount |

## Project fields

A project uses name, category, state, district, block, village, description, beneficiaries, estimated_cost, annual_operating_cost, status, start_year, target_year, and the seven integer score fields: urgency, service_gap, equity, feasibility, resilience, sustainability, and inclusion.

Money values are INR, must be finite and non-negative (capital cost must be greater than zero), and are capped to prevent unbounded numeric input. Beneficiaries must be an integer from zero to one billion. Years must be from 2000 to 2100 and the target year cannot precede the start year.

## Error format

All API errors use a structured object with an error.code and error.message field. Validation failures return 422, malformed requests 400, oversized bodies 413, missing resources 404, and persistence failures 500. Clients should branch on the stable code field.

## Regional coverage response

GET /api/analytics/regions groups project records by the case-insensitive combination of their entered state and district labels. It returns state_count, district_count, project_count, total_investment, largest_district_share_percent, and up to eight investment-ranked region rows. Each row includes state, district, project_count, investment, investment_share_percent, and beneficiaries.

The endpoint is an administrative aggregation only. RIPE does not infer geographic coordinates, district boundaries, or actual service areas. Beneficiary figures are sums of record-level inputs and may double-count people where project catchments overlap.
