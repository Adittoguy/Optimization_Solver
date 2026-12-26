"""Chapter 5 scenario and reference arithmetic checks."""

import unittest
from math import comb
from optimization_solver.linear_programming import LinearProgram, SimplexSolver
from optimization_solver.learning.unit5 import EXAMPLES


class CompletionTests(unittest.TestCase):
    """Validate the newly exposed sensitivity scenarios."""

    # // Function Name : test_scenarios
    # // Description   : Verify chapter resource and profit changes.
    # // Input         : Reference models.
    # // Output        : Assertions.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_scenarios(self):
        """Check exact objectives and candidate basis counts."""
        solver = SimplexSolver()
        g, c, a, b, s = EXAMPLES["Gears and bushes (§5.2.4)"]
        m = LinearProgram(c, a, b, s, g)
        self.assertAlmostEqual(solver.sensitivity(m, b=[50, 120])[1]["objective"], 1520)
        self.assertAlmostEqual(solver.sensitivity(m, c=[60, 80])[1]["objective"], 2080)
        g, c, a, b, s = EXAMPLES["Exercises 1.6–1.7"]
        m = LinearProgram(c, a, b, s, g)
        self.assertAlmostEqual(solver.sensitivity(m, b=[4200, 3300])[1]["objective"], 6300)
        self.assertAlmostEqual(solver.sensitivity(m, c=[50, 55])[1]["objective"], 9750)
        self.assertEqual(comb(20, 5), 15504)
        self.assertEqual(comb(10, 5), 252)
