"""Integration tests for equivalent LP and graphical models."""

import unittest
from optimization_solver.lp_integration import LPIntegration
from optimization_solver.constrained import ConstrainedProblem
from optimization_solver.learning.unit5 import EXAMPLES
from optimization_solver.linear_programming import LinearProgram, SimplexSolver


class LPIntegrationTests(unittest.TestCase):
    """Check input validation and cross-method consistency."""

    # // Function Name : test_question
    # // Description   : Validate explicit mathematical input and rejection cases.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_question(self):
        """Parse the reference simplex example and reject unsupported input."""
        m = LPIntegration.from_question(
            "Maximize 4x1+x2\nSubject to\n2x1+x2<=20\n7x1+x2<=49\nx1,x2>=0"
        )
        self.assertAlmostEqual(SimplexSolver().solve(m)["objective"], 31.6)
        for q in [
            "Maximize x1*x2\nSubject to\nx1+x2<=2",
            "Maximize x1+5\nSubject to\nx1<=2",
            "Maximize x2\nSubject to\nx2<=2",
            "Produce more widgets",
        ]:
            with self.assertRaises(ValueError):
                LPIntegration.from_question(q)

    # // Function Name : test_comparison
    # // Description   : Compare equivalent reference models.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_comparison(self):
        """Verify all two-variable presets and protect unrestricted models."""
        for goal, c, A, b, senses in EXAMPLES.values():
            if len(c) == 2:
                self.assertTrue(LPIntegration.compare(LinearProgram(c, A, b, senses, goal))[1])
        p = ConstrainedProblem.parse("min", "x1+x2", "x1+x2>=1")
        with self.assertRaises(ValueError):
            LPIntegration.convert(p)
        p = ConstrainedProblem.parse("max", "x1+x2", "x1+x2<=2\nx1,x2>=0")
        self.assertTrue(LPIntegration.compare(LPIntegration.convert(p))[1])
