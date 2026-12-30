"""Tests for undiscounted lifecycle-cost projections."""

from __future__ import annotations

import unittest

from ripe.lifecycle import lifecycle_cost_summary


class LifecycleCostTests(unittest.TestCase):
    def test_projects_capital_and_operating_cost_over_requested_horizon(self) -> None:
        result = lifecycle_cost_summary(
            [
                {
                    "name": "Village water system",
                    "category": "water",
                    "state": "Uttar Pradesh",
                    "district": "Lucknow",
                    "estimated_cost": 2_500_000,
                    "annual_operating_cost": 85_000,
                }
            ],
            horizon_years=5,
        )

        self.assertEqual(result["capital_cost_total"], 2_500_000)
        self.assertEqual(result["annual_operating_cost_total"], 85_000)
        self.assertEqual(result["operating_cost_over_horizon"], 425_000)
        self.assertEqual(result["lifecycle_cost_total"], 2_925_000)
        self.assertEqual(result["operating_cost_share_percent"], 14.5)
        self.assertEqual(result["top_projects"][0]["lifecycle_cost"], 2_925_000)

    def test_zero_operating_cost_has_zero_lifecycle_operating_share(self) -> None:
        result = lifecycle_cost_summary(
            [{"name": "Capital-only project", "estimated_cost": 100, "annual_operating_cost": 0}]
        )

        self.assertEqual(result["lifecycle_cost_total"], 100)
        self.assertEqual(result["operating_cost_share_percent"], 0.0)

    def test_empty_portfolio_returns_zero_totals(self) -> None:
        result = lifecycle_cost_summary([])

        self.assertEqual(result["project_count"], 0)
        self.assertEqual(result["capital_cost_total"], 0.0)
        self.assertEqual(result["annual_operating_cost_total"], 0.0)
        self.assertEqual(result["operating_cost_over_horizon"], 0.0)
        self.assertEqual(result["lifecycle_cost_total"], 0.0)
        self.assertEqual(result["top_projects"], [])

    def test_ranks_largest_lifecycle_cost_first_with_stable_ties(self) -> None:
        result = lifecycle_cost_summary(
            [
                {"name": "Water", "estimated_cost": 100, "annual_operating_cost": 0},
                {"name": "Road", "estimated_cost": 80, "annual_operating_cost": 4},
                {"name": "Bridge", "estimated_cost": 80, "annual_operating_cost": 4},
            ],
            horizon_years=5,
        )

        self.assertEqual([row["name"] for row in result["top_projects"]], ["Bridge", "Road", "Water"])

    def test_rejects_invalid_horizon_types_and_ranges(self) -> None:
        for horizon in (True, 2.5, "5", 0, 51):
            with self.subTest(horizon=horizon):
                with self.assertRaises(ValueError):
                    lifecycle_cost_summary([], horizon_years=horizon)

    def test_notice_discloses_undiscounted_constant_cost_assumption(self) -> None:
        notice = lifecycle_cost_summary([])["notice"].lower()

        self.assertIn("undiscounted", notice)
        self.assertIn("assumed constant", notice)
        self.assertIn("no inflation", notice)


if __name__ == "__main__":
    unittest.main()
