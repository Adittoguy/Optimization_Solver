"""Regression coverage for the shared Unit 4/5 graphical workspace."""

import unittest
from unittest.mock import MagicMock
from optimization_solver.learning.unit5 import UnitFiveLab, EXAMPLES
from optimization_solver.linear_programming import LinearProgram, SimplexSolver


class UnitFiveGeometryTests(unittest.TestCase):
    """Exercise actual shared rendering with a mocked Streamlit surface."""

    # // Function Name : test_shared_workspace
    # // Description   : Verify plots, objective lines and feasibility controls.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_shared_workspace(self):
        """Check every two-variable preset and its independent objective."""
        for name, (goal, c, A, b, senses) in EXAMPLES.items():
            if len(c) != 2:
                continue
            with self.subTest(name=name):
                model = LinearProgram(c, A, b, senses, goal)
                result = SimplexSolver().solve(model)
                st = MagicMock()
                st.columns.return_value = [MagicMock(), MagicMock()]
                st.number_input.return_value = 0.0
                UnitFiveLab().render_geometry(st, model, result)
                st.warning.assert_not_called()
                fig = st.plotly_chart.call_args.args[0]
                self.assertEqual(st.plotly_chart.call_args.kwargs["key"], "u5_geo_plot")
                self.assertEqual(fig.layout.dragmode, "pan")
                self.assertIn("Objective level", [t.name for t in fig.data])
                self.assertIn("Inspected points", [t.name for t in fig.data])
                self.assertEqual(st.number_input.call_count, 2)
                self.assertTrue(fig.to_json())

    # // Function Name : test_exceptional_statuses
    # // Description   : Render infeasible and unbounded LPs without false optima.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_exceptional_statuses(self):
        """Keep the graph available even when no optimal point exists."""
        for model in (
            LinearProgram([1, 1], [[1, 0], [1, 0]], [0, 1], ["<=", ">="]),
            LinearProgram([1, 1], [[1, 0]], [1], [">="]),
        ):
            result = SimplexSolver().solve(model)
            st = MagicMock()
            st.columns.return_value = [MagicMock(), MagicMock()]
            st.number_input.return_value = 0.0
            UnitFiveLab().render_geometry(st, model, result)
            fig = st.plotly_chart.call_args.args[0]
            self.assertNotIn("Objective level", [t.name for t in fig.data])
            self.assertNotIn("Best point", [t.name for t in fig.data])
            st.warning.assert_not_called()
