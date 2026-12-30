"""Undiscounted lifecycle-cost projections for existing RIPE project records."""

from __future__ import annotations

from math import fsum
from typing import Any


MIN_HORIZON_YEARS = 1
MAX_HORIZON_YEARS = 50


def lifecycle_cost_summary(
    projects: list[dict[str, Any]], *, horizon_years: int = 5
) -> dict[str, Any]:
    """Project capital plus constant annual operating costs over a fixed horizon.

    This is an undiscounted planning estimate. It does not model inflation,
    escalation, residual value, financing, replacement cycles, or timing within
    a year. The caller must not describe the result as NPV.
    """
    if isinstance(horizon_years, bool) or not isinstance(horizon_years, int):
        raise ValueError("Horizon years must be an integer.")
    if not MIN_HORIZON_YEARS <= horizon_years <= MAX_HORIZON_YEARS:
        raise ValueError(
            f"Horizon years must be between {MIN_HORIZON_YEARS} and {MAX_HORIZON_YEARS}."
        )

    rows: list[dict[str, Any]] = []
    for project in projects:
        capital_cost = float(project["estimated_cost"])
        annual_operating_cost = float(project.get("annual_operating_cost", 0))
        operating_cost = annual_operating_cost * horizon_years
        lifecycle_cost = capital_cost + operating_cost
        rows.append(
            {
                "name": str(project.get("name", "")),
                "category": str(project.get("category", "")),
                "state": str(project.get("state", "")),
                "district": str(project.get("district", "")),
                "capital_cost": round(capital_cost, 2),
                "annual_operating_cost": round(annual_operating_cost, 2),
                "operating_cost_over_horizon": round(operating_cost, 2),
                "lifecycle_cost": round(lifecycle_cost, 2),
            }
        )

    capital_total = fsum(row["capital_cost"] for row in rows)
    annual_operating_total = fsum(row["annual_operating_cost"] for row in rows)
    operating_total = fsum(row["operating_cost_over_horizon"] for row in rows)
    lifecycle_total = capital_total + operating_total

    rows.sort(key=lambda row: (-row["lifecycle_cost"], row["name"].casefold()))
    return {
        "horizon_years": horizon_years,
        "project_count": len(rows),
        "capital_cost_total": round(capital_total, 2),
        "annual_operating_cost_total": round(annual_operating_total, 2),
        "operating_cost_over_horizon": round(operating_total, 2),
        "lifecycle_cost_total": round(lifecycle_total, 2),
        "operating_cost_share_percent": (
            round(operating_total / lifecycle_total * 100, 1)
            if lifecycle_total
            else 0.0
        ),
        "top_projects": rows[:5],
        "notice": (
            "Undiscounted estimate: capital cost is counted once and annual "
            "operating cost is assumed constant for each year in the selected "
            "horizon. No inflation, escalation, discounting, financing, replacement "
            "cycles, or residual value is modelled."
        ),
    }
