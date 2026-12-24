"""Domain rules for rural infrastructure project planning and evaluation."""

from __future__ import annotations

import math
import uuid
from datetime import date, datetime, timezone
from typing import Any


CATEGORIES: dict[str, str] = {
    "roads": "Rural roads and bridges",
    "water": "Drinking water",
    "sanitation": "Sanitation and waste",
    "energy": "Energy and electrification",
    "health": "Health facilities",
    "education": "Education facilities",
    "digital": "Digital connectivity",
    "irrigation": "Irrigation and drainage",
    "housing": "Community facilities and housing",
    "other": "Other infrastructure",
}

STATUSES: dict[str, str] = {
    "proposed": "Proposed",
    "planning": "Planning",
    "approved": "Approved",
    "in_progress": "In progress",
    "completed": "Completed",
    "on_hold": "On hold",
}

SCORE_WEIGHTS: dict[str, float] = {
    "urgency": 0.25,
    "service_gap": 0.20,
    "equity": 0.15,
    "feasibility": 0.10,
    "resilience": 0.10,
    "sustainability": 0.10,
    "inclusion": 0.10,
}

SCORE_LABELS: dict[str, str] = {
    "urgency": "Urgency",
    "service_gap": "Service gap",
    "equity": "Equity impact",
    "feasibility": "Implementation feasibility",
    "resilience": "Climate and disaster resilience",
    "sustainability": "Long-term sustainability",
    "inclusion": "Community inclusion",
}

MAX_MONEY = 1_000_000_000_000_000.0
MAX_BENEFICIARIES = 1_000_000_000


class ValidationError(ValueError):
    """Raised when project or scenario input fails domain validation."""


def _text(value: Any, field: str, *, minimum: int = 1, maximum: int = 120, required: bool = True) -> str:
    if value is None:
        value = ""
    if not isinstance(value, str):
        raise ValidationError(f"{field} must be text.")
    cleaned = " ".join(value.strip().split())
    if required and len(cleaned) < minimum:
        raise ValidationError(f"{field} must contain at least {minimum} character(s).")
    if len(cleaned) > maximum:
        raise ValidationError(f"{field} must not exceed {maximum} characters.")
    return cleaned


def _integer(value: Any, field: str, minimum: int, maximum: int) -> int:
    if isinstance(value, bool):
        raise ValidationError(f"{field} must be an integer.")
    if isinstance(value, int):
        number = value
    elif isinstance(value, float) and math.isfinite(value) and value.is_integer():
        number = int(value)
    elif isinstance(value, str) and value.strip().isdigit():
        number = int(value.strip())
    else:
        raise ValidationError(f"{field} must be an integer.")
    if not minimum <= number <= maximum:
        raise ValidationError(f"{field} must be between {minimum} and {maximum}.")
    return number


def _money(value: Any, field: str, *, allow_zero: bool) -> float:
    if isinstance(value, bool):
        raise ValidationError(f"{field} must be a valid amount.")
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValidationError(f"{field} must be a valid amount.") from exc
    if not math.isfinite(number):
        raise ValidationError(f"{field} must be a finite amount.")
    lower_ok = number >= 0 if allow_zero else number > 0
    if not lower_ok or number > MAX_MONEY:
        qualifier = "zero or more" if allow_zero else "greater than zero"
        raise ValidationError(f"{field} must be {qualifier} and no more than {MAX_MONEY:.0f}.")
    return round(number, 2)


def validate_project(payload: dict[str, Any], existing: dict[str, Any] | None = None) -> dict[str, Any]:
    """Validate a create/update payload and return a normalized project record."""
    if not isinstance(payload, dict):
        raise ValidationError("Project payload must be a JSON object.")
    source = dict(existing or {})
    source.update(payload)

    category = _text(source.get("category"), "Category", maximum=32)
    if category not in CATEGORIES:
        raise ValidationError(f"Category must be one of: {', '.join(CATEGORIES)}.")
    status = _text(source.get("status", "proposed"), "Status", maximum=32)
    if status not in STATUSES:
        raise ValidationError(f"Status must be one of: {', '.join(STATUSES)}.")

    current_year = date.today().year
    start_year = _integer(source.get("start_year", current_year), "Start year", 2000, 2100)
    target_year = _integer(source.get("target_year", start_year), "Target year", 2000, 2100)
    if target_year < start_year:
        raise ValidationError("Target year cannot be earlier than start year.")

    factors = {
        field: _integer(source.get(field, 3), SCORE_LABELS[field], 1, 5)
        for field in SCORE_WEIGHTS
    }
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return {
        "id": (existing.get("id") if existing else str(uuid.uuid4())),
        "name": _text(source.get("name"), "Project name", maximum=120),
        "category": category,
        "state": _text(source.get("state"), "State", maximum=80),
        "district": _text(source.get("district"), "District", maximum=80),
        "block": _text(source.get("block"), "Block", maximum=80),
        "village": _text(source.get("village"), "Village", maximum=100),
        "description": _text(source.get("description", ""), "Description", maximum=1000, required=False),
        "beneficiaries": _integer(source.get("beneficiaries", 0), "Beneficiaries", 0, MAX_BENEFICIARIES),
        "estimated_cost": _money(source.get("estimated_cost"), "Estimated capital cost (INR)", allow_zero=False),
        "annual_operating_cost": _money(source.get("annual_operating_cost", 0), "Annual operating cost (INR)", allow_zero=True),
        **factors,
        "status": status,
        "start_year": start_year,
        "target_year": target_year,
        "created_at": source.get("created_at") or now,
        "updated_at": now,
    }


def score_project(project: dict[str, Any]) -> dict[str, Any]:
    """Return the weighted priority score and a criterion-level explanation."""
    breakdown: list[dict[str, Any]] = []
    total = 0.0
    for key, weight in SCORE_WEIGHTS.items():
        rating = int(project[key])
        points = (rating / 5.0) * weight * 100.0
        total += points
        breakdown.append({
            "key": key,
            "label": SCORE_LABELS[key],
            "rating": rating,
            "weight": weight,
            "points": round(points, 2),
        })
    cost_per_beneficiary = (
        project["estimated_cost"] / project["beneficiaries"]
        if project["beneficiaries"] > 0 else None
    )
    return {
        "score": round(total, 1),
        "band": "High priority" if total >= 75 else "Medium priority" if total >= 50 else "Needs assessment",
        "breakdown": breakdown,
        "cost_per_beneficiary": round(cost_per_beneficiary, 2) if cost_per_beneficiary is not None else None,
    }


def enrich_project(project: dict[str, Any]) -> dict[str, Any]:
    return {**project, "priority": score_project(project)}


def validate_budget(value: Any) -> float:
    return _money(value, "Scenario budget (INR)", allow_zero=True)


def build_budget_scenario(projects: list[dict[str, Any]], budget: float) -> dict[str, Any]:
    """Build a deterministic score-per-cost greedy scenario, not an optimizer."""
    eligible_statuses = {"proposed", "planning", "approved"}
    candidates = [p for p in projects if p["status"] in eligible_statuses]
    ranked = sorted(
        candidates,
        key=lambda p: (
            -(score_project(p)["score"] / p["estimated_cost"]),
            -score_project(p)["score"],
            p["estimated_cost"],
            p["name"].casefold(),
        ),
    )
    remaining = budget
    selected: list[dict[str, Any]] = []
    deferred: list[dict[str, Any]] = []
    for project in ranked:
        item = enrich_project(project)
        if project["estimated_cost"] <= remaining:
            selected.append(item)
            remaining = round(remaining - project["estimated_cost"], 2)
        else:
            deferred.append(item)

    committed = round(sum(p["estimated_cost"] for p in selected), 2)
    selected_beneficiaries = sum(p["beneficiaries"] for p in selected)
    return {
        "method": "greedy_priority_per_rupee",
        "method_label": "Priority score per rupee (greedy heuristic)",
        "budget": round(budget, 2),
        "committed": committed,
        "remaining": round(max(0.0, budget - committed), 2),
        "utilization_percent": round((committed / budget) * 100, 1) if budget else 0.0,
        "selected_beneficiaries": selected_beneficiaries,
        "selected_count": len(selected),
        "eligible_count": len(candidates),
        "selected": selected,
        "deferred": deferred,
        "excluded_count": len(projects) - len(candidates),
        "notice": "This deterministic greedy scenario is a discussion aid, not a globally optimal portfolio or an approval decision.",
    }


def dashboard_metrics(projects: list[dict[str, Any]]) -> dict[str, Any]:
    enriched = [enrich_project(project) for project in projects]
    total_cost = round(sum(p["estimated_cost"] for p in projects), 2)
    category_counts = {key: 0 for key in CATEGORIES}
    status_counts = {key: 0 for key in STATUSES}
    for project in projects:
        category_counts[project["category"]] += 1
        status_counts[project["status"]] += 1
    ranked = sorted(enriched, key=lambda p: (-p["priority"]["score"], p["name"].casefold()))
    return {
        "project_count": len(projects),
        "total_estimated_cost": total_cost,
        "total_beneficiaries": sum(p["beneficiaries"] for p in projects),
        "active_count": sum(1 for p in projects if p["status"] == "in_progress"),
        "completed_count": status_counts["completed"],
        "average_priority_score": round(sum(p["priority"]["score"] for p in enriched) / len(enriched), 1) if enriched else 0.0,
        "category_counts": category_counts,
        "status_counts": status_counts,
        "top_projects": ranked[:5],
    }
