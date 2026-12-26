"""Regression tests for supplemental LP diagnostics and shared UI labels."""

import unittest
from pathlib import Path
import numpy as np
from optimization_solver.linear_programming import LinearProgram, SimplexSolver
from optimization_solver.lp_advanced import LPAdvanced


class AdvancedLPTests(unittest.TestCase):
    """Verify numerical diagnostics and selector configuration."""

    # // Function Name : test_ranges
    # // Description   : Verify marginal values and allowable ranges.
    # // Input         : None
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_ranges(self):
        """Check resource slopes and basis intervals on the gears model."""
        m = LinearProgram([40, 50], [[1, 2], [4, 3]], [40, 120], ["<=", "<="])
        r, p = LPAdvanced.basis_sensitivity(m, SimplexSolver().solve(m))
        np.testing.assert_allclose([v["Marginal value"] for v in r], [16, 6])
        self.assertAlmostEqual(r[0]["Minimum RHS"], 30)
        self.assertAlmostEqual(r[0]["Maximum RHS"], 80)
        self.assertAlmostEqual(p[0]["Minimum coefficient"], 25)
        self.assertAlmostEqual(p[0]["Maximum coefficient"], 200 / 3)

    # // Function Name : test_solid
    # // Description   : Verify tetrahedron and reject unbounded geometry.
    # // Input         : None
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_solid(self):
        """Check a unit tetrahedron and an unbounded region."""
        m = LinearProgram([1, 1, 1], [[1, 1, 1]], [1], ["<="])
        p, f = LPAdvanced.solid(m)
        self.assertEqual(p.shape, (4, 3))
        self.assertEqual(f.shape, (4, 3))
        self.assertTrue(np.all(p.sum(axis=1) <= 1 + 1e-8))
        with self.assertRaises(ValueError):
            LPAdvanced.solid(LinearProgram([1, 1, 1], [[1, 1, 1]], [1], [">="]))

    # // Function Name : test_workspace
    # // Description   : Verify horizontal workspace selectors.
    # // Input         : None
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_workspace(self):
        """Check source configuration for each solver workspace."""
        root = Path(__file__).resolve().parents[1]
        for path in [
            "app.py",
            "optimization_solver/learning/unit1.py",
            "optimization_solver/learning/unit3.py",
            "optimization_solver/learning/unit4.py",
            "optimization_solver/learning/unit5.py",
        ]:
            import ast

            tree = ast.parse((root / path).read_text())
            radios = [
                node
                for node in ast.walk(tree)
                if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "radio"
                and any(
                    kw.arg == "key"
                    and isinstance(kw.value, ast.Constant)
                    and str(kw.value.value).endswith("_workspace")
                    for kw in node.keywords
                )
            ]
            self.assertEqual(len(radios), 1)
            call = radios[0]
            self.assertEqual(ast.literal_eval(call.args[0]), "Workspace")
            self.assertTrue(
                ast.literal_eval(
                    next(kw.value for kw in call.keywords if kw.arg == "horizontal")
                )
            )

    # // Function Name : test_constraint_planes
    # // Description   : Check plane clipping and boundary coordinates.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_constraint_planes(self):
        """A unit tetrahedron has a triangular boundary in the unit box."""
        m = LinearProgram([1, 1, 1], [[1, 1, 1]], [1], ["<="])
        planes = LPAdvanced.constraint_planes(m, [1, 1, 1])
        self.assertEqual(len(planes), 1)
        i, q = planes[0]
        self.assertEqual(i, 0)
        self.assertEqual(q.shape, (3, 3))
        np.testing.assert_allclose(q.sum(axis=1), 1)
        self.assertTrue(np.all(q >= 0) and np.all(q <= 1))
