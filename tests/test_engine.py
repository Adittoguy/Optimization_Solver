"""Integration regression tests for central dispatch and exports."""

import unittest
import tempfile
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
from optimization_solver.engine import OptimizationEngine


class EngineTests(unittest.TestCase):
    """Exercise all registered algorithms, sign restoration and export."""

    # //////////////////////////////////////////////////////////////
    # // Function Name : test_dispatch
    # // Description   : See docstring.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def test_dispatch(self):
        """Execute every registered method through the natural language analyzer."""
        cases = [
            ("fixed interval", "over [0,5]", "delta 0.5"),
            ("variable interval", "over [0,5]", "delta 0.5"),
            ("golden section", "over [0,5]", "tolerance 0.001"),
            ("interval halving", "over [0,5]", "tolerance 0.001"),
            ("bisection", "over [0,5]", "tolerance 0.001"),
            ("secant", "over [0,5]", "tolerance 0.001"),
            ("newton-raphson", "with initial guess 1", "tolerance 0.001"),
            ("univariate search", "with initial point 0", "alpha=0.5 delta=0.1 tolerance 0.01"),
            ("hooke-jeeves", "with initial point 0", "alpha=0.5 delta=0.1 tolerance 0.01"),
        ]
        for method, domain, params in cases:
            with self.subTest(method=method):
                run = OptimizationEngine().solve(
                    f"Minimize f(x) = (x-2)**2 {domain} using {method} with {params}"
                )
                self.assertTrue(run.result.converged)
                if "interval" in method and method != "interval halving":
                    self.assertTrue(run.result.bracket[0] <= 2 <= run.result.bracket[1])
                else:
                    self.assertAlmostEqual(run.result.solution[0], 2, delta=0.05)

    # //////////////////////////////////////////////////////////////
    # // Function Name : test_maximize
    # // Description   : See docstring.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def test_maximize(self):
        """Restore objective and derivative signs without modifying internal history."""
        run = OptimizationEngine().solve(
            "Maximize f(x) = 10-(x-2)**2 over [0,5] using bisection with tolerance 0.001"
        )
        self.assertAlmostEqual(run.result.objective_value, 10, places=5)
        self.assertEqual(
            run.result.iterations[0]["derivative"],
            -run.internal_result.iterations[0]["derivative"],
        )

    # //////////////////////////////////////////////////////////////
    # // Function Name : test_missing
    # // Description   : See docstring.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def test_missing(self):
        """Reject incomplete requests."""
        with self.assertRaises(ValueError):
            OptimizationEngine().solve("Minimize f(x) = x**2 using golden section")

    # //////////////////////////////////////////////////////////////
    # // Function Name : test_export
    # // Description   : See docstring.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def test_export(self):
        """Generate real reports and plots in a temporary directory."""
        engine = OptimizationEngine()
        run = engine.solve(
            "Minimize f(x) = (x-2)**2 over [0,5] using golden section with tolerance 0.001"
        )
        with tempfile.TemporaryDirectory() as tmp:
            paths, warnings = engine.export(run, Path(tmp) / "run")
            self.assertFalse(warnings)
            self.assertEqual(len(paths), 6)
            self.assertTrue(all(p.stat().st_size > 0 for p in paths))
