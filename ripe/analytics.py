"""Administrative-area portfolio analytics for the RIPE dashboard.

The output intentionally groups records by their entered state and district
labels. It does not infer coordinates, boundaries, service areas, or population
coverage from those labels.
"""

from __future__ import annotations

from math import fsum
from typing import Any


def _normalise_label(value: Any) -> str:
    return " ".join(str(value or "").strip().split())


def regional_coverage(projects: list[dict[str, Any]], *, limit: int = 8) -> dict[str, Any]:
    """Summarise projects and investment by case-insensitive state/district.

    The first spelling encountered is retained for display. Beneficiary values
    are summed as entered and may overlap across projects or catchments.
    """
    grouped: dict[tuple[str, str], dict[str, Any]] = {}
    states: dict[str, str] = {}

    for project in projects:
        state = _normalise_label(project.get("state"))
        district = _normalise_label(project.get("district"))
        state_key = state.casefold()
        district_key = district.casefold()
        states.setdefault(state_key, state)

        key = (state_key, district_key)
        region = grouped.setdefault(
            key,
            {
                "state": state,
                "district": district,
                "project_count": 0,
                "investment_values": [],
                "beneficiaries": 0,
            },
        )
        region["project_count"] += 1
        region["investment_values"].append(float(project["estimated_cost"]))
        region["beneficiaries"] += int(project.get("beneficiaries", 0))

    total_investment = fsum(
        value for region in grouped.values() for value in region["investment_values"]
    )
    regions: list[dict[str, Any]] = []
    for region in grouped.values():
        investment = fsum(region["investment_values"])
        regions.append(
            {
                "state": region["state"],
                "district": region["district"],
                "project_count": region["project_count"],
                "investment": round(investment, 2),
                "investment_share_percent": (
                    round(investment / total_investment * 100, 1)
                    if total_investment
                    else 0.0
                ),
                "beneficiaries": region["beneficiaries"],
            }
        )

    regions.sort(
        key=lambda item: (
            -item["investment"],
            -item["project_count"],
            item["state"].casefold(),
            item["district"].casefold(),
        )
    )
    top_region_share = regions[0]["investment_share_percent"] if regions else 0.0

    return {
        "state_count": len(states),
        "district_count": len(grouped),
        "project_count": len(projects),
        "total_investment": round(total_investment, 2),
        "largest_district_share_percent": top_region_share,
        "regions": regions[: max(0, limit)],
        "notice": (
            "Administrative grouping uses the state and district labels entered "
            "for each project; it is not a geographic map or a verified service-area "
            "measure. Beneficiary totals are record-level sums and may overlap."
        ),
    }
