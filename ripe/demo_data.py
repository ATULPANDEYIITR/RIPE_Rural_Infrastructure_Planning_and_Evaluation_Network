"""Clearly labelled illustrative projects for a first-run demonstration."""

from __future__ import annotations

from .domain import validate_project
from .store import DataStore


DEMO_PROJECTS = [
    {
        "name": "[DEMO] Piped drinking water extension",
        "category": "water", "state": "Uttar Pradesh", "district": "Sample district",
        "block": "North block", "village": "Rampur sample village",
        "description": "Illustrative record only. Replace with verified field data before use.",
        "beneficiaries": 1850, "estimated_cost": 4200000, "annual_operating_cost": 145000,
        "urgency": 5, "service_gap": 5, "equity": 5, "feasibility": 4,
        "resilience": 4, "sustainability": 4, "inclusion": 5,
        "status": "proposed", "start_year": 2027, "target_year": 2028,
    },
    {
        "name": "[DEMO] All-weather village road repair",
        "category": "roads", "state": "Uttar Pradesh", "district": "Sample district",
        "block": "East block", "village": "Shivpur sample village",
        "description": "Illustrative record only. Engineering condition survey is required.",
        "beneficiaries": 3200, "estimated_cost": 6800000, "annual_operating_cost": 210000,
        "urgency": 4, "service_gap": 4, "equity": 4, "feasibility": 5,
        "resilience": 3, "sustainability": 4, "inclusion": 4,
        "status": "planning", "start_year": 2027, "target_year": 2028,
    },
    {
        "name": "[DEMO] Primary health sub-centre upgrade",
        "category": "health", "state": "Uttar Pradesh", "district": "Sample district",
        "block": "South block", "village": "Kalyan sample village",
        "description": "Illustrative record only. Clinical service and staffing review is required.",
        "beneficiaries": 2400, "estimated_cost": 9100000, "annual_operating_cost": 520000,
        "urgency": 4, "service_gap": 4, "equity": 5, "feasibility": 3,
        "resilience": 4, "sustainability": 3, "inclusion": 5,
        "status": "approved", "start_year": 2027, "target_year": 2029,
    },
    {
        "name": "[DEMO] Solar-powered community water pump",
        "category": "energy", "state": "Uttar Pradesh", "district": "Sample district",
        "block": "West block", "village": "Basant sample village",
        "description": "Illustrative record only. Solar yield and water-table checks are required.",
        "beneficiaries": 950, "estimated_cost": 2600000, "annual_operating_cost": 80000,
        "urgency": 3, "service_gap": 4, "equity": 4, "feasibility": 4,
        "resilience": 5, "sustainability": 5, "inclusion": 4,
        "status": "in_progress", "start_year": 2026, "target_year": 2027,
    },
    {
        "name": "[DEMO] School sanitation block",
        "category": "sanitation", "state": "Uttar Pradesh", "district": "Sample district",
        "block": "Central block", "village": "Saraswati sample village",
        "description": "Illustrative record only. Accessibility and water availability checks are required.",
        "beneficiaries": 540, "estimated_cost": 1750000, "annual_operating_cost": 65000,
        "urgency": 4, "service_gap": 5, "equity": 5, "feasibility": 5,
        "resilience": 3, "sustainability": 4, "inclusion": 5,
        "status": "completed", "start_year": 2025, "target_year": 2026,
    },
]


def seed_demo_data(store: DataStore) -> int:
    """Seed examples only when the data store is empty; never overwrite user data."""
    if store.list_projects():
        return 0
    for payload in DEMO_PROJECTS:
        store.add_project(validate_project(payload))
    return len(DEMO_PROJECTS)
