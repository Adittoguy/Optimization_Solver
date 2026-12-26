"""Regression tests for iteration reporting."""

import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from openpyxl import load_workbook
import pandas as pd
from optimization_solver.models import OptimizationResult
from optimization_solver.reporting import IterationReporter


class ReportingTests(unittest.TestCase):
    """Verify export fidelity and edge cases."""

    # ///////////////////////////////////////////////////////////////////////////////////////////////
    # // Function Name : test_exports
    # // Description   : Check numeric fidelity, labels and workbook structure.
    # // Input         : self
    # // Output        : See docstring and return value.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # ///////////////////////////////////////////////////////////////////////////////////////////////
    def test_exports(self):
        """Check numeric fidelity, labels and workbook structure."""
        r = OptimizationResult(
            "fixed_interval_bracketing",
            (1.5,),
            0.481689123456,
            True,
            "Bracket found",
            [{"iteration": 1, "x": 1.5, "fx": 0.481689123456}],
            (1, 2),
        )
        reporter = IterationReporter(r, 3)
        with TemporaryDirectory() as d:
            csv = reporter.export_csv(Path(d) / "r.csv")
            xlsx = reporter.export_excel(Path(d) / "r.xlsx")
            self.assertAlmostEqual(pd.read_csv(csv)["f(x)"][0], r.objective_value, places=12)
            wb = load_workbook(xlsx)
            self.assertEqual(wb.sheetnames, ["Summary", "Iterations"])
            self.assertAlmostEqual(wb["Iterations"]["C2"].value, r.objective_value, places=12)
            wb.close()
        self.assertIn("Sampled point", reporter.render())
        self.assertEqual(r.iterations[0]["fx"], 0.481689123456)

    # ///////////////////////////////////////////////////////////////////////////////////////////////

    # // Function Name : test_empty

    # // Description   : Handle a failed solver with no iteration history.

    # // Input         : self

    # // Output        : See docstring and return value.

    # // Author        : Aditya Bhaskar Sanap

    # // Date          : 01/12/2026

    # ///////////////////////////////////////////////////////////////////////////////////////////////

    def test_empty(self):
        """Handle a failed solver with no iteration history."""
        reporter = IterationReporter(OptimizationResult("bisection"))
        self.assertTrue(reporter.table().empty)
        self.assertIn("False", reporter.render())

    # ///////////////////////////////////////////////////////////////////////////////////////////////

    # // Function Name : test_precision

    # // Description   : Reject invalid display precision.

    # // Input         : self

    # // Output        : See docstring and return value.

    # // Author        : Aditya Bhaskar Sanap

    # // Date          : 01/12/2026

    # ///////////////////////////////////////////////////////////////////////////////////////////////

    def test_precision(self):
        """Reject invalid display precision."""
        with self.assertRaises(ValueError):
            IterationReporter(OptimizationResult("test"), -1)
