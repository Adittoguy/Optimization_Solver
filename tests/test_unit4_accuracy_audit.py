"""Independent Chapter 4 checks."""

import unittest
from optimization_solver.constrained import ConstrainedProblem, GraphicalSolver
from optimization_solver.learning.unit4 import EXAMPLES


class UnitFourAccuracyTests(unittest.TestCase):
    """Verify missing exercise and invalid feasibility inputs."""

    # // Function Name : test_redundancy
    # // Description   : Check individual redundancy using maximum residuals.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_redundancy(self):
        """Check Exercise 4.9 against independently derived results."""
        p = ConstrainedProblem.parse(*EXAMPLES["Exercise 4.9"])
        r = GraphicalSolver().solve(p)
        self.assertAlmostEqual(r.value, 2223000 / 7)
        redundant = []
        for i, c in enumerate(p.constraints):
            q = ConstrainedProblem(
                "max", c.expression, p.variables, p.constraints[:i] + p.constraints[i + 1 :]
            )
            result = GraphicalSolver().solve(q)
            if result.value is not None and result.value <= 0:
                redundant.append(i)
        self.assertEqual(redundant, [1, 2, 4])

    # // Function Name : test_invalid_points
    # // Description   : Reject malformed points and contradictory constant constraints.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_invalid_points(self):
        """Check feasibility validation and nonlinear constant contradiction."""
        p = ConstrainedProblem.parse("max", "x1*x2", "x1>=0\n1<=0")
        self.assertFalse(p.feasible((1,)))
        self.assertFalse(p.feasible((1, 2, 3)))
        self.assertFalse(p.feasible((1, float("nan"))))
        self.assertEqual(GraphicalSolver().solve(p).status, "infeasible")
