"""Regression tests for selectable methods and observed comparisons."""

import unittest
from optimization_solver.comparison import MethodComparison
from optimization_solver.recommendation import RecommendationEngine
from optimization_solver.engine import OptimizationEngine


class ComparisonTests(unittest.TestCase):
    """Exercise user examples and method selection constraints."""

    # // Function Name : test_five_questions
    # // Description   : Verify all four bounded solvers against exact minima.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def test_five_questions(self):
        """Check convergence and objective accuracy on the supplied examples."""
        for expr, bounds, x, y in [
            ("x**2+128/x", "2,6", 4, 48),
            ("x**4-8*x**2+16", "1,4", 2, 0),
            ("x**3-6*x**2+9*x+15", "2,5", 3, 15),
            ("x**2+250/x", "2,8", 5, 75),
            ("x**2+54/x", "2,5", 3, 27),
        ]:
            with self.subTest(expr=expr):
                q = f"Minimize f(x) = {expr} over [{bounds}] with tolerance 0.01."
                runs = MethodComparison().compare(
                    q, ["bisection", "secant", "golden_section", "interval_halving"]
                )
                for item in runs:
                    self.assertIsNotNone(item.result, item.error)
                    self.assertTrue(item.result.result.converged)
                    self.assertAlmostEqual(item.result.result.solution[0], x, delta=0.02)
                    self.assertAlmostEqual(item.result.result.objective_value, y, delta=0.001)
                self.assertEqual(len(MethodComparison().table(runs)), 4)

    # // Function Name : test_policies
    # // Description   : Verify policy differences and midpoint shortcut.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def test_policies(self):
        """Ensure the recommendation priority is selectable."""
        q = "Minimize x**2+54/x over [2,5] tolerance 0.01"
        for policy, key in [
            ("reliability", "bisection"),
            ("efficiency", "secant"),
            ("derivative-free", "golden_section"),
        ]:
            self.assertEqual(
                [
                    r.method
                    for r in RecommendationEngine().recommend(q, policy=policy)
                    if r.status == "Recommended"
                ],
                [key],
            )
        q = "Minimize x**2+128/x over [2,6] tolerance 0.01"
        self.assertEqual(
            [
                r.method
                for r in RecommendationEngine().recommend(q, policy="efficiency")
                if r.status == "Recommended"
            ],
            ["bisection"],
        )

    # // Function Name : test_override
    # // Description   : Verify explicit method override and bounds preservation.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def test_override(self):
        """Keep original requested method by default and reject incompatible overrides."""
        q = "Minimize x**2+54/x over [2,5] using Golden Section with tolerance 0.01"
        self.assertEqual(OptimizationEngine().solve(q).analysis.method, "golden_section")
        self.assertEqual(
            OptimizationEngine().solve(q, method_override="secant").analysis.method, "secant"
        )
        with self.assertRaises(ValueError):
            MethodComparison().compare(q, ["newton_raphson"])

    # // Function Name : test_maximization
    # // Description   : Verify original objective orientation.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def test_maximization(self):
        """Compare maximizers using restored objective values."""
        runs = MethodComparison().compare(
            "Maximize -x**2 over [-2,2] tolerance 0.01", ["bisection", "golden_section"]
        )
        self.assertEqual(MethodComparison().table(runs)[0]["Gap to best observed"], 0)
