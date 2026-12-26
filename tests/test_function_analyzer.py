"""Regression tests for conservative mathematical classification."""

import unittest
from optimization_solver.function_analyzer import FunctionAnalyzer


class FunctionAnalyzerTests(unittest.TestCase):
    """Exercise scalar and multivariable evidence without numerical dispatch."""

    # // Function Name : test_profiles
    # // Description   : Verify symbolic classifications and unresolved cases.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def test_profiles(self):
        """Check expected evidence across representative functions."""
        a = FunctionAnalyzer()
        for expr, bounds, goal, curvature, mode in [
            (
                "x**4-3*x**3+2",
                (1, 3),
                "minimize",
                "neither convex nor concave",
                "unimodal (monotone allowed)",
            ),
            ("x**2+54/x", (2, 5), "minimize", "convex", "unimodal (monotone allowed)"),
            ("3+14*t-5*t**2", (0, 5), "maximize", "concave", "unimodal (monotone allowed)"),
            ("(x**2-1)**2", (-2, 2), "minimize", "neither convex nor concave", "not unimodal"),
            ("x+y", None, "minimize", "affine", "unknown"),
            ("x*y", None, "minimize", "neither convex nor concave", "unknown"),
            ("x1-x2+2*x1**2+2*x1*x2+x2**2", None, "minimize", "convex", "unknown"),
        ]:
            with self.subTest(expr=expr):
                r = a.analyze(expr, goal, bounds)
                self.assertEqual(r.curvature, curvature)
                self.assertEqual(r.unimodality, mode)
        self.assertEqual(a.analyze("1/x", bounds=(-1, 1)).continuity, "not continuous on scope")
        self.assertEqual(a.analyze("abs(x)", bounds=(-1, 1)).differentiability, "unknown")
        self.assertEqual(
            a.analyze("x1-x2+2*x1**2+2*x1*x2+x2**2").stationary_points, ("(-1, 3/2)",)
        )
        with self.assertRaises(ValueError):
            a.analyze("x**2", bounds=(2, 1))
