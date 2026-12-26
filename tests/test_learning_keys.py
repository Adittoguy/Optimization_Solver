"""Regression checks for chart and control key separation."""

import unittest
from unittest.mock import Mock
import plotly.graph_objects as go
from optimization_solver.learning.labs import VisualLabs


class LearningKeyTests(unittest.TestCase):
    """Check chart namespace and modern width argument."""

    # // Function Name : test_chart_keys
    # // Description   : Verify chart keys cannot collide with known sliders.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_chart_keys(self):
        """Check both reported collisions through the shared plot helper."""
        st = Mock()
        for key in ("chord", "pareto"):
            fig = go.Figure()
            VisualLabs().plot(st, fig, key)
            st.plotly_chart.assert_called_with(fig, width="stretch", key="u1_chart_" + key)
