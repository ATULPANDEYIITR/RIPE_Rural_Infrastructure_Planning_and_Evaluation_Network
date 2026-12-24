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
| GET | /api/dashboard | Portfolio counts, investment, beneficiaries, and top projects |
| POST | /api/scenarios | Build a budget scenario from a JSON body with a budget amount |

## Project fields

A project uses name, category, state, district, block, village, description, beneficiaries, estimated_cost, annual_operating_cost, status, start_year, target_year, and the seven integer score fields: urgency, service_gap, equity, feasibility, resilience, sustainability, and inclusion.

Money values are INR, must be finite and non-negative (capital cost must be greater than zero), and are capped to prevent unbounded numeric input. Beneficiaries must be an integer from zero to one billion. Years must be from 2000 to 2100 and the target year cannot precede the start year.

## Error format

All API errors use a structured object with an error.code and error.message field. Validation failures return 422, malformed requests 400, oversized bodies 413, missing resources 404, and persistence failures 500. Clients should branch on the stable code field.
