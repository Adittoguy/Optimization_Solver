"""Regression coverage for compact display and recorded iteration counts."""

import unittest
import pandas as pd
from app import EXAMPLES
from optimization_solver.engine import OptimizationEngine
from optimization_solver.number_formatter import format_value, iteration_count
from optimization_solver.ui_components import display_frame, compact_figure
from optimization_solver.interactive_visualization import InteractiveVisualizer


class PresentationTests(unittest.TestCase):
    """Verify display-only transformations across the existing solvers."""

    # // Function Name : test_numbers
    # // Description   : Check scientific notation and nested coordinates.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def test_numbers(self):
        """Check compact values without rounding tiny nonzero numbers to zero."""
        self.assertEqual(format_value(2e-130), "2e-130")
        self.assertEqual(format_value(-2e-17), "-2e-17")
        self.assertEqual(format_value((1.6, 2.4000000000000004)), "(1.6, 2.4)")
        self.assertEqual(format_value(0.5199999999999995), "0.52")
        self.assertEqual(format_value(1e8), "1e8")
        self.assertEqual(format_value(0.01, 0), "1e-2")
        frame = pd.DataFrame({"Objective Value": [2e-130]})
        self.assertEqual(display_frame(frame).iloc[0, 0], "2e-130")
        self.assertEqual(frame.iloc[0, 0], 2e-130)

    # // Function Name : test_iterations_and_figures
    # // Description   : Check recorded indices and Plotly formatting.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def test_iterations_and_figures(self):
        """Exercise all example solvers and scalar, contour and surface plots."""
        for name, question in EXAMPLES.items():
            with self.subTest(name=name):
                run = OptimizationEngine().solve(question)
                rows = run.result.iterations
                self.assertEqual(
                    [r["iteration"] for r in rows],
                    list(range(1, iteration_count(run.result) + 1)),
                )
                if rows:
                    visual = InteractiveVisualizer(run)
                    compact_figure(visual.figure(1))
                    compact_figure(visual.convergence_figure())
                    if len(run.analysis.variables) == 2:
                        compact_figure(visual.figure(1, True))
