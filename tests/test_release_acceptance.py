"""Independent exact reference checks for the release checkpoint."""

import unittest
import sympy as sp
from optimization_solver.constrained import ConstrainedProblem, GraphicalSolver
from optimization_solver.learning.unit4 import EXAMPLES


class ReleaseAcceptanceTests(unittest.TestCase):
    """Check both optimization directions and exact reference bounds."""

    # // Function Name : test_exercise_43_both_directions
    # // Description   : Verify the convex objective on the reference polygon.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_exercise_43_both_directions(self):
        """Minimum follows x<=3; maximum follows convexity and vertex values."""
        x, y = sp.symbols("x y")
        f = (x - 4) ** 2 + (y - 2) ** 2
        vertices = [(0, 0), (3, 0), (3, sp.Rational(7, 2)), (0, 5)]
        self.assertEqual(max(f.subs({x: a, y: b}) for a, b in vertices), 25)
        for goal, point, value in [("min", (3, 2), 1), ("max", (0, 5), 25)]:
            p = ConstrainedProblem.parse(goal, *EXAMPLES["Exercise 4.3"][1:])
            self.assertTrue(p.feasible(point))
            result = GraphicalSolver().solve(p)
            self.assertAlmostEqual(result.value, value)
            self.assertEqual(result.point, point)

    # // Function Name : test_exercise_44_upper_bound
    # // Description   : Verify the exact upper bound by completing the square.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_exercise_44_upper_bound(self):
        """The second constraint implies f<=8-(y-18)^2/18."""
        y = sp.Symbol("y")
        self.assertEqual(sp.expand(-10 - y * y / 18 + 2 * y - (8 - (y - 18) ** 2 / 18)), 0)
        p = ConstrainedProblem.parse(*EXAMPLES["Exercise 4.4"])
        self.assertTrue(p.feasible((28, 18)))
        result = GraphicalSolver().solve(p)
        self.assertAlmostEqual(result.value, 8)
        self.assertEqual(result.point, (28, 18))
