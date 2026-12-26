"""Independent LP validation against HiGHS and exact reference answers."""

import unittest
import numpy as np
from scipy.optimize import linprog
from optimization_solver.linear_programming import LinearProgram, SimplexSolver
from optimization_solver.learning.unit5 import EXAMPLES


class LinearProgrammingTests(unittest.TestCase):
    """Check reference models and exceptional cases."""

    # // Function Name : test_reference_models
    # // Description   : See function docstring.
    # // Input         : See signature.
    # // Output        : See return value.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_reference_models(self):
        """Compare all examples with an independent LP implementation."""
        for name, (g, c, A, b, s) in EXAMPLES.items():
            with self.subTest(name=name):
                model = LinearProgram(c, A, b, s, g)
                r = SimplexSolver().solve(model)
                sign = 1 if g == "min" else -1
                aa = np.array(A) * np.array([1 if v == "<=" else -1 for v in s])[:, None]
                bb = np.array(b) * np.array([1 if v == "<=" else -1 for v in s])
                ref = linprog(sign * np.array(c), A_ub=aa, b_ub=bb, method="highs")
                self.assertTrue(ref.success)
                self.assertEqual(r["status"], "optimal")
                self.assertAlmostEqual(r["objective"], sign * ref.fun, places=6)

    # // Function Name : test_standard
    # // Description   : See function docstring.
    # // Input         : See signature.
    # // Output        : See return value.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_standard(self):
        """Verify RHS normalization and slack signs."""
        A, b, names, basis = LinearProgram(
            [1], [[1], [1], [-1]], [2, 1, -3], ["<=", ">=", "<="]
        ).standard()
        np.testing.assert_array_equal(A[:, 1:], np.diag([1, -1, -1]))
        np.testing.assert_array_equal(b, [2, 1, 3])

    # // Function Name : test_statuses
    # // Description   : See function docstring.
    # // Input         : See signature.
    # // Output        : See return value.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_statuses(self):
        """Distinguish infeasible, unbounded and equality cases."""
        solver = SimplexSolver()
        self.assertEqual(
            solver.solve(LinearProgram([1], [[1], [1]], [1, 2], ["<=", ">="]))["status"],
            "infeasible",
        )
        self.assertEqual(
            solver.solve(LinearProgram([1], [[1]], [1], [">="]))["status"], "unbounded"
        )
        self.assertAlmostEqual(
            solver.solve(LinearProgram([1], [[1], [2]], [2, 4], ["=", "="]))["objective"], 2
        )

    # // Function Name : test_tableau
    # // Description   : See function docstring.
    # // Input         : See signature.
    # // Output        : See return value.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_tableau(self):
        """Check reference pivots and final objective."""
        m = LinearProgram([4, 1], [[2, 1], [7, 1]], [20, 49], ["<=", "<="])
        r = SimplexSolver().solve(m)
        self.assertEqual(r["history"][0]["entering"], "x1")
        self.assertEqual(r["history"][0]["leaving"], "s2")
        self.assertAlmostEqual(r["objective"], 31.6)
        self.assertEqual(len(m.basic_solutions()), 6)

    # // Function Name : test_sensitivity
    # // Description   : See function docstring.
    # // Input         : See signature.
    # // Output        : See return value.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_sensitivity(self):
        """Verify resource change against independently solved scenario."""
        m = LinearProgram([40, 50], [[1, 2], [4, 3]], [40, 120], ["<=", "<="])
        old, new = SimplexSolver().sensitivity(m, b=[50, 120])
        self.assertAlmostEqual(old["objective"], 1360)
        self.assertAlmostEqual(new["objective"], 1520)
