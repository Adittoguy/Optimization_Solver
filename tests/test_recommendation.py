"""Regression checks for conservative method recommendations."""

import unittest
from optimization_solver.recommendation import RecommendationEngine


class RecommendationTests(unittest.TestCase):
    """Check bounded, unbounded and derivative-free cases."""

    # // Function Name : test_recommendations
    # // Description   : Verify recommendation rules and exclusions.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def test_recommendations(self):
        """Verify all nine methods are evaluated and bounds are preserved."""
        cases = [
            (
                "Minimize x**2 + 54/x over [2,5] tolerance 0.01",
                "golden_section",
                "newton_raphson",
                "Not applicable",
            ),
            (
                "Maximize -x**2 over [-2,2] tolerance 0.01",
                "bisection",
                "hooke_jeeves",
                "Not applicable",
            ),
            (
                "Minimize x**2 over [-2,2] tolerance 0.01 without derivatives",
                "golden_section",
                "bisection",
                "Not applicable",
            ),
            (
                "Minimize x**2 with initial point 1 tolerance 0.01",
                "newton_raphson",
                "golden_section",
                "Conditional",
            ),
            (
                "Minimize x**2+y**2 with initial point (1,1) alpha=0.5 delta=0.1 tolerance=0.01",
                "hooke_jeeves",
                "bisection",
                "Not applicable",
            ),
            (
                "Minimize 1/x over [-1,1] tolerance 0.01",
                None,
                "golden_section",
                "Not applicable",
            ),
            (
                "Minimize (x**2-1)**2 over [-2,2] tolerance 0.01",
                None,
                "golden_section",
                "Conditional",
            ),
            (
                "Minimize x**2 over [-2,2] using Newton-Raphson with initial point 1 tolerance 0.01",
                "bisection",
                "newton_raphson",
                "Not applicable",
            ),
        ]
        for q, best, key, status in cases:
            with self.subTest(question=q):
                rows = RecommendationEngine().recommend(q)
                self.assertEqual(len(rows), 9)
                self.assertEqual(
                    [r.method for r in rows if r.status == "Recommended"],
                    [best] if best else [],
                )
                self.assertEqual(next(r.status for r in rows if r.method == key), status)
