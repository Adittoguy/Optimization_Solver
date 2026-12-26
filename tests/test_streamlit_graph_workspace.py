"""Real widget regression for Unit 4, when Streamlit is available."""

import unittest
from pathlib import Path
from optimization_solver.learning.navigation import UnitNavigation

try:
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest = None


@unittest.skipIf(AppTest is None, "Streamlit is not installed")
class StreamlitGraphTests(unittest.TestCase):
    """Verify the simplified graphical workspace."""

    # // Function Name : test_graph_controls
    # // Description   : Exercise actual Unit 4 widget transitions.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_graph_controls(self):
        """Solve and inspect a point without widget errors."""
        app = AppTest.from_file(
            str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60
        ).run()
        app.sidebar.radio(key="nav_unit").set_value(UnitNavigation.UNITS[3]).run()
        app.selectbox(key="u4_example").set_value("Exercise 4.2").run()
        app.button(key="u4_solve").click().run()
        self.assertFalse(app.exception)
        key = "u4_geo_1"
        app.number_input(key=key + "_x").set_value(12.0).run()
        app.number_input(key=key + "_y").set_value(9.0).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["u4_geo_model"][1].value, 75)
        self.assertEqual(
            {w.key for w in app.number_input if w.key.startswith(key)}, {key + "_x", key + "_y"}
        )
