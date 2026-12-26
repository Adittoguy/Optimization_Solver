"""Exercise actual Plotly construction with a lightweight UI double."""

import unittest
from unittest.mock import Mock
from optimization_solver.learning.labs import VisualLabs


class LearningVisualTests(unittest.TestCase):
    """Check representative visual paths without a Streamlit server."""

    # // Function Name : test_visual_paths
    # // Description   : Render selected labs and check unique chart keys.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_visual_paths(self):
        """Build real Plotly figures using default widget inputs."""
        for name in (
            "box",
            "aquarium",
            "region",
            "extrema",
            "convexity",
            "pareto",
            "variables",
            "tsp",
        ):
            with self.subTest(lab=name):
                st = Mock()
                st.slider.side_effect = lambda label, lo, hi, value, **kw: value
                st.radio.side_effect = lambda label, options, **kw: options[0]
                st.number_input.return_value = 50
                st.checkbox.return_value = True
                getattr(VisualLabs(), name)(st)
                keys = [call.kwargs["key"] for call in st.plotly_chart.call_args_list]
                self.assertTrue(keys)
                self.assertEqual(len(keys), len(set(keys)))
                for call in st.plotly_chart.call_args_list:
                    call.args[0].to_json()
