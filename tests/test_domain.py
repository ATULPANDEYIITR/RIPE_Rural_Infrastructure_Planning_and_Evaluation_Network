from __future__ import annotations

import math
import unittest

from ripe.domain import (
    SCORE_WEIGHTS, ValidationError, build_budget_scenario, dashboard_metrics,
    score_project, validate_budget, validate_project,
)
from tests.helpers import PROJECT


class ProjectValidationTests(unittest.TestCase):
    def test_valid_project_is_normalized(self) -> None:
        project = validate_project(PROJECT)
        self.assertEqual(project["category"], "water")
        self.assertEqual(project["beneficiaries"], 1250)
        self.assertEqual(len(project["id"]), 36)
        self.assertIn("updated_at", project)

    def test_all_required_fields_are_checked(self) -> None:
        payload = dict(PROJECT)
        payload["district"] = "  "
        with self.assertRaisesRegex(ValidationError, "District"):
            validate_project(payload)

    def test_rejects_unknown_status_and_category(self) -> None:
        with self.assertRaises(ValidationError):
            validate_project({**PROJECT, "status": "cancelled"})
        with self.assertRaises(ValidationError):
            validate_project({**PROJECT, "category": "airport"})

    def test_rejects_invalid_numeric_values_and_year_range(self) -> None:
        for changes in (
            {"beneficiaries": -1}, {"beneficiaries": 1.5}, {"estimated_cost": 0},
            {"estimated_cost": math.inf}, {"urgency": 6}, {"target_year": 2020},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValidationError):
                validate_project({**PROJECT, **changes})

    def test_update_preserves_identifier_and_creation_time(self) -> None:
        original = validate_project(PROJECT)
        updated = validate_project({"name": "Updated name"}, existing=original)
        self.assertEqual(updated["id"], original["id"])
        self.assertEqual(updated["created_at"], original["created_at"])
        self.assertEqual(updated["name"], "Updated name")


class ScoringTests(unittest.TestCase):
    def test_weights_sum_to_one(self) -> None:
        self.assertAlmostEqual(sum(SCORE_WEIGHTS.values()), 1.0)

    def test_maximum_rating_produces_100(self) -> None:
        project = validate_project({**PROJECT, **{key: 5 for key in SCORE_WEIGHTS}})
        score = score_project(project)
        self.assertEqual(score["score"], 100.0)
        self.assertEqual(score["band"], "High priority")

    def test_minimum_rating_produces_20(self) -> None:
        project = validate_project({**PROJECT, **{key: 1 for key in SCORE_WEIGHTS}})
        self.assertEqual(score_project(project)["score"], 20.0)

    def test_zero_beneficiaries_has_no_cost_ratio(self) -> None:
        project = validate_project({**PROJECT, "beneficiaries": 0})
        self.assertIsNone(score_project(project)["cost_per_beneficiary"])


class ScenarioTests(unittest.TestCase):
    def test_budget_scenario_is_deterministic_and_within_budget(self) -> None:
        projects = [
            validate_project({**PROJECT, "name": "Water project", "estimated_cost": 100}),
            validate_project({**PROJECT, "name": "Road project", "category": "roads", "estimated_cost": 200}),
            validate_project({**PROJECT, "name": "Completed project", "status": "completed", "estimated_cost": 50}),
        ]
        first = build_budget_scenario(projects, 150)
        second = build_budget_scenario(projects, 150)
        self.assertEqual([p["id"] for p in first["selected"]], [p["id"] for p in second["selected"]])
        self.assertLessEqual(first["committed"], 150)
        self.assertEqual(first["excluded_count"], 1)

    def test_budget_accepts_zero_and_rejects_negative_or_non_finite(self) -> None:
        self.assertEqual(validate_budget(0), 0.0)
        for value in (-1, math.inf, "not a number"):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                validate_budget(value)

    def test_dashboard_empty_and_populated_portfolios(self) -> None:
        empty = dashboard_metrics([])
        self.assertEqual(empty["project_count"], 0)
        project = validate_project(PROJECT)
        populated = dashboard_metrics([project])
        self.assertEqual(populated["project_count"], 1)
        self.assertEqual(populated["total_beneficiaries"], 1250)
        self.assertEqual(populated["category_counts"]["water"], 1)


    def test_breakdown_contributions_sum_to_displayed_score(self) -> None:
        project = validate_project(PROJECT)
        result = score_project(project)
        self.assertAlmostEqual(round(sum(item["points"] for item in result["breakdown"]), 1), result["score"])

    def test_project_larger_than_budget_is_deferred(self) -> None:
        project = validate_project({**PROJECT, "estimated_cost": 1000})
        scenario = build_budget_scenario([project], 999)
        self.assertEqual(scenario["selected_count"], 0)
        self.assertEqual([item["id"] for item in scenario["deferred"]], [project["id"]])


if __name__ == "__main__":
    unittest.main()
