"""Textbook-aligned UI regression checks using real Plotly figures."""

import unittest
from unittest.mock import MagicMock
import numpy as np
from optimization_solver.learning.labs import VisualLabs
from optimization_solver.learning.gradient_labs import GradientLabs
from optimization_solver.learning.gradient import GradientProblem


class TextbookCleanupTests(unittest.TestCase):
    """Check replacement graphs and protected interactivity."""

    # // Function Name : test_aquarium
    # // Description   : Verify fixed equation limit and retained 3D chart.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_aquarium(self):
        """No interpretation selector; Eq. 1.11 sets the height range."""
        st = MagicMock()
        st.slider.side_effect = lambda label, lo, hi, value, **kw: value
        VisualLabs().aquarium(st)
        st.radio.assert_not_called()
        self.assertEqual(st.slider.call_args.args[2], 100.0)
        self.assertEqual(st.plotly_chart.call_count, 2)
        first, second = st.plotly_chart.call_args_list
        self.assertEqual(first.args[0].data[0].type, "mesh3d")
        self.assertEqual(second.kwargs["key"], "u1_chart_aquarium")

    # // Function Name : test_pareto
    # // Description   : Verify plotted readings and selectable trade-off.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_pareto(self):
        """Approximate figure readings decrease in the second objective."""
        st = MagicMock()
        st.slider.return_value = 6
        VisualLabs().pareto(st)
        front, selected = st.plotly_chart.call_args.args[0].data
        self.assertTrue(np.all(np.diff(front.x) > 0))
        self.assertTrue(np.all(np.diff(front.y) < 0))
        self.assertEqual(selected.x[0], front.x[6])

    # // Function Name : test_discrete
    # // Description   : Verify catalogue plot without assumed member length.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_discrete(self):
        """All 42 permitted areas remain selectable."""
        st = MagicMock()
        st.radio.return_value = "Discrete"
        st.select_slider.return_value = 1.62
        VisualLabs().variables(st)
        st.slider.assert_not_called()
        self.assertEqual(len(st.plotly_chart.call_args.args[0].data[0].x), 42)

    # // Function Name : test_tours
    # // Description   : Check all three symmetric four-city routes.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_tours(self):
        """Table 1.2 routes are closed, distinct and visit each city once."""
        tours = set()
        for i in range(1, 4):
            st = MagicMock()
            st.number_input.return_value = 4
            st.checkbox.return_value = True
            st.slider.side_effect = lambda label, lo, hi, value, **kw: 4 if lo == 2 else i
            VisualLabs().tsp(st)
            route = tuple(st.plotly_chart.call_args.args[0].data[0].text)
            self.assertEqual(route[0], route[-1])
            self.assertEqual(len(set(route[:-1])), 4)
            tours.add(route)
        self.assertEqual(len(tours), 3)

    # // Function Name : test_gradient_markers
    # // Description   : Verify actual objective heights on new 3D markers.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_gradient_markers(self):
        """The start and last markers use the supplied problem, not generic data."""
        st = MagicMock()
        GradientLabs().plots(st, GradientProblem("3*x1**2+x2**2", 2), [(4, 4), (0, 0)], "test")
        surface, contour = st.plotly_chart.call_args_list
        self.assertEqual(surface.kwargs["key"], "test_surface")
        self.assertEqual(contour.kwargs["key"], "test_contour")
        trace = surface.args[0].data[-1]
        np.testing.assert_allclose(trace.z, [64, 0])
