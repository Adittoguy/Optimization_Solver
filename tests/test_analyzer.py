"""Regression tests for extraction and selection."""

import unittest
from optimization_solver.analyzer import OptimizationAnalyzer


class AnalyzerTests(unittest.TestCase):
    """Exercise supported question forms and clarification paths."""

    # // Function Name: test_cases
    # // Description: Verify question extraction and selection.
    # // Input: self
    # // Output: None
    # // Author: Aditya Bhaskar Sanap
    # // Date: 01/12/2026
    def test_cases(self):
        """Check explicit methods, automatic selection and invalid inputs."""
        cases = [
            (
                "Minimize f(x) = x² - 6x + 10 over [0, 5] using Golden Section Search with precision 0.001",
                "golden_section",
                True,
            ),
            ("Minimize x**2 + 54/x over [2,5] with tolerance .01", "golden_section", True),
            (
                "Minimize x**2 using Newton-Raphson with initial guess 1 and tolerance .01",
                "newton_raphson",
                True,
            ),
            ("Maximize -x**2 over [-2,2] with tolerance .01", "bisection", True),
            (
                "Minimize x**2+y**2 with initial point (2,3) alpha=.5 delta=.1 tolerance=.01",
                "hooke_jeeves",
                True,
            ),
            ("Minimize x**2 over [0,5] using Golden Section Search", "golden_section", False),
            ("Minimize x**2 over [1,5] using Secant with tolerance .01", "secant", False),
            (
                "Minimize x**2+y**2 over [0,5] using Bisection with tolerance .01",
                "bisection",
                False,
            ),
            (
                "Minimize x**2 over [-2,2] with tolerance .01 subject to x > 0",
                None,
                False,
            ),
            (
                "Minimize x**2 over [-2,2] using fixed interval with delta .5",
                "fixed_bracketing",
                True,
            ),
        ]
        for q, method, ready in cases:
            with self.subTest(q=q):
                r = OptimizationAnalyzer().analyze(q)
                self.assertEqual(r.method, method)
                self.assertEqual(r.ready, ready, r.missing)
                if "subject to" in q:
                    self.assertTrue(r.constraints)
                    self.assertIn("entire search interval", r.missing[0])
