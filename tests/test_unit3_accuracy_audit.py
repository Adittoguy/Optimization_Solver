"""Independent exact checks of Chapter 3 calculations and stopping messages."""

import unittest
import sympy as sp
from optimization_solver.learning.gradient import GradientProblem


class UnitThreeAccuracyAudit(unittest.TestCase):
    """Check reference examples and stationary nonminimum cases."""

    # // Function Name : test_exact_reference_rows
    # // Description   : Verify exact first three descent updates and conjugate result.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_exact_reference_rows(self):
        """Check independently derived rational values."""
        p = GradientProblem("x1^2+2*x2^2-4*x1-2*x1*x2", 2)
        r = p.steepest([1, 1], max_iterations=3)
        for row, alpha, point, value in zip(
            r["rows"],
            [sp.Rational(1, 4), sp.Rational(1, 2), sp.Rational(1, 4)],
            [
                (2, sp.Rational(1, 2)),
                (sp.Rational(5, 2), sp.Rational(3, 2)),
                (3, sp.Rational(5, 4)),
            ],
            [sp.Rational(-11, 2), sp.Rational(-27, 4), sp.Rational(-59, 8)],
        ):
            self.assertEqual(row["alpha"], alpha)
            self.assertEqual(tuple(row["updated"]), point)
            self.assertEqual(row["value"], value)
        cg = p.conjugate([1, 1])
        self.assertEqual(cg["rows"][1]["beta"], sp.Rational(1, 4))
        self.assertEqual(tuple(cg["point"]), (4, 2))
        self.assertEqual(cg["value"], -8)

    # // Function Name : test_stationary_nonminimum
    # // Description   : Check negative curvature warnings for both methods.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_stationary_nonminimum(self):
        """Keep gradient stopping distinct from optimality."""
        for source in ("-x1^2-x2^2", "x1^2-x2^2"):
            p = GradientProblem(source, 2)
            for method in (p.steepest, p.conjugate):
                r = method([0, 0])
                self.assertTrue(r["converged"])
                self.assertIn("rules out", r["message"])
                self.assertEqual(r["rows"], [])

    # // Function Name : test_exercise_directions
    # // Description   : Verify Exercise 3.6 directional derivatives.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_exercise_directions(self):
        """Check both direction exercises using exact arithmetic."""
        self.assertEqual(GradientProblem("(x1-2)^2+x2^2", 2).direction([1, 0.5], [2, 2])[1], -2)
        self.assertEqual(
            GradientProblem("x1^2+x2^2+x3^2", 3).direction([1, 2, -1], [-2, -4, 2])[1], -24
        )
