"""Tests for administrative regional coverage analytics."""

from __future__ import annotations

import unittest

from ripe.analytics import regional_coverage


class RegionalCoverageTests(unittest.TestCase):
    def test_groups_case_and_whitespace_variants_in_same_region(self) -> None:
        result = regional_coverage(
            [
                {
                    "state": " Uttar Pradesh ",
                    "district": "Lucknow",
                    "estimated_cost": 10_000_000,
                    "beneficiaries": 120,
                },
                {
                    "state": "uttar   pradesh",
                    "district": " LUCKNOW ",
                    "estimated_cost": 5_000_000,
                    "beneficiaries": 80,
                },
            ]
        )

        self.assertEqual(result["state_count"], 1)
        self.assertEqual(result["district_count"], 1)
        self.assertEqual(result["project_count"], 2)
        self.assertEqual(result["total_investment"], 15_000_000)
        self.assertEqual(result["largest_district_share_percent"], 100.0)
        self.assertEqual(result["regions"][0]["state"], "Uttar Pradesh")
        self.assertEqual(result["regions"][0]["district"], "Lucknow")
        self.assertEqual(result["regions"][0]["beneficiaries"], 200)

    def test_ranks_regions_by_investment_and_breaks_ties_deterministically(self) -> None:
        projects = [
            {"state": "Bihar", "district": "Patna", "estimated_cost": 20, "beneficiaries": 2},
            {"state": "Uttar Pradesh", "district": "Kanpur", "estimated_cost": 20, "beneficiaries": 3},
            {"state": "Uttar Pradesh", "district": "Agra", "estimated_cost": 40, "beneficiaries": 4},
        ]

        result = regional_coverage(projects)

        self.assertEqual(
            [(row["state"], row["district"]) for row in result["regions"]],
            [("Uttar Pradesh", "Agra"), ("Bihar", "Patna"), ("Uttar Pradesh", "Kanpur")],
        )
        self.assertEqual(result["regions"][1]["investment_share_percent"], 25.0)
        self.assertEqual(result["regions"][2]["investment_share_percent"], 25.0)

    def test_distinguishes_same_district_name_in_different_states(self) -> None:
        result = regional_coverage(
            [
                {"state": "State A", "district": "Central", "estimated_cost": 100, "beneficiaries": 1},
                {"state": "State B", "district": "Central", "estimated_cost": 100, "beneficiaries": 1},
            ]
        )

        self.assertEqual(result["state_count"], 2)
        self.assertEqual(result["district_count"], 2)
        self.assertEqual(len(result["regions"]), 2)

    def test_empty_portfolio_returns_zeroed_metrics(self) -> None:
        result = regional_coverage([])

        self.assertEqual(result["state_count"], 0)
        self.assertEqual(result["district_count"], 0)
        self.assertEqual(result["project_count"], 0)
        self.assertEqual(result["total_investment"], 0.0)
        self.assertEqual(result["largest_district_share_percent"], 0.0)
        self.assertEqual(result["regions"], [])

    def test_limits_display_rows_without_changing_overall_totals(self) -> None:
        projects = [
            {"state": "State", "district": f"District {i}", "estimated_cost": i, "beneficiaries": 0}
            for i in range(1, 11)
        ]

        result = regional_coverage(projects, limit=3)

        self.assertEqual(len(result["regions"]), 3)
        self.assertEqual(result["district_count"], 10)
        self.assertEqual(result["total_investment"], 55.0)

    def test_notice_discloses_administrative_and_beneficiary_limitations(self) -> None:
        notice = regional_coverage([])["notice"].lower()

        self.assertIn("not a geographic map", notice)
        self.assertIn("may overlap", notice)


if __name__ == "__main__":
    unittest.main()
