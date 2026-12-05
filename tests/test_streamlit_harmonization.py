"""Real Streamlit widget integration checks, when Streamlit is installed."""
import unittest
from pathlib import Path
try:
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest=None


@unittest.skipIf(AppTest is None,'Streamlit is not installed')
class StreamlitHarmonizationTests(unittest.TestCase):
    """Exercise actual widget callbacks and reruns rather than mocked UI."""

    # // Function Name : test_workspaces
    # // Description   : Navigate workspaces, load exercises and switch units.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_workspaces(self):
        """Verify real session-state rules during repeated workspace transitions."""
        app=AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'app.py'),default_timeout=60).run()
        self.assertFalse(app.exception)
        self.assertIn('Unit 2 — Single Variable Optimization Methods', app.sidebar.radio(key='nav_unit').options)
        app.radio(key='u2_workspace').set_value('Textbook Examples & Exercises').run()
        self.assertFalse(app.exception)
        app.button(key='u2_ex_load_0').click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.radio(key='u2_workspace').value,'Numerical Solver')
        self.assertIn('20-2*x',app.text_area(key='question').value)
        app.sidebar.radio(key='nav_unit').set_value('Unit 3 — Gradient-Based Methods').run()
        self.assertFalse(app.exception)
        for _ in range(2):
            app.sidebar.button(key='u3_solver_load').click().run()
            self.assertFalse(app.exception)
        app.button(key='u3_analyze').click().run()
        self.assertFalse(app.exception)
        app.button(key='u3_solve').click().run()
        self.assertFalse(app.exception)
        self.assertEqual([tab.label for tab in app.tabs],['Analysis','Iterations','Graphs','Downloads'])
        app.sidebar.radio(key='nav_unit').set_value('Unit 2 — Single Variable Optimization Methods').run()
        self.assertFalse(app.exception)
        app.sidebar.radio(key='nav_unit').set_value('Unit 3 — Gradient-Based Methods').run()
        self.assertFalse(app.exception)
