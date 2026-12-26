"""Regression tests for figure generation and export."""

import unittest
import tempfile
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from optimization_solver.visualization import OptimizationVisualizer
from optimization_solver.models import OptimizationResult


class VisualizationTests(unittest.TestCase):
    """Verify figure contracts and domain masking."""

    # // Function Name : test_single
    # // Description : Verify single-variable plots and PNG export.
    # // Input : None
    # // Output : None
    # // Author : Aditya Bhaskar Sanap
    # // Date : 01/12/2026
    def test_single(self):
        """Check objective, derivative, convergence and interval plots."""
        r = OptimizationResult(
            "test", (1,), 1, True, iterations=[dict(x=1, fx=1, lower=0.5, upper=2)]
        )
        v = OptimizationVisualizer("1/x", r)
        figs = [
            v.objective((-1, 1), samples=3),
            v.derivatives((0.5, 2)),
            v.convergence(),
            v.intervals(),
        ]
        with tempfile.TemporaryDirectory() as d:
            for i, fig in enumerate(figs):
                p = v.save(fig, Path(d) / f"{i}.png")
                self.assertGreater(p.stat().st_size, 100)
                plt.close(fig)

    # // Function Name : test_landscape
    # // Description : Verify two-variable plots.
    # // Input : None
    # // Output : None
    # // Author : Aditya Bhaskar Sanap
    # // Date : 01/12/2026
    def test_landscape(self):
        """Check contour and surface creation and dimension validation."""
        v = OptimizationVisualizer(
            "x**2+y**2",
            OptimizationResult(
                "test", (0, 0), 0, True, iterations=[dict(previous=(1, 1), point=(0, 0), fx=0)]
            ),
        )
        for surface in (False, True):
            plt.close(v.landscape((-2, 2), (-2, 2), surface=surface))
        with self.assertRaises(ValueError):
            v.objective((-1, 1))
