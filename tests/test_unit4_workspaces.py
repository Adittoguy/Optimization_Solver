"""Regression checks for the Chapter 4 learning workspaces."""

import unittest
from unittest.mock import MagicMock, patch
from optimization_solver.learning.unit4 import UnitFourLab, LESSONS, EXAMPLES


class UnitFourWorkspaceTests(unittest.TestCase):
    """Verify routing and real mathematical lesson results."""

    # // Function Name : test_lessons
    # // Description   : Render every lesson using the real solver.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_lessons(self):
        """Check lesson graph rendering and expected objective values."""
        expected = [38, -0.5, None, None, 7, 317571.4285714286, 400]
        for topic, value in zip(LESSONS, expected):
            with (
                self.subTest(topic=topic),
                patch("optimization_solver.learning.unit4.GraphWorkspace") as graph,
            ):
                st = MagicMock()
                st.radio.return_value = "Learn the Methods"
                st.selectbox.return_value = topic
                UnitFourLab().render(st)
                _, p, r, key = graph.return_value.render.call_args.args
                self.assertTrue(key.startswith("u4_learn_"))
                if value is None:
                    self.assertIn(r.status, ("infeasible", "unbounded"))
                else:
                    self.assertAlmostEqual(r.value, value, places=5)
                st.button.assert_not_called()

    # // Function Name : test_practice
    # // Description   : Verify independent exercise state and goal selection.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_practice(self):
        """Show a maximization exercise without mutating numerical solver state."""
        st = MagicMock()
        st.session_state = {}
        st.radio.side_effect = ["Examples & Exercises", "max"]
        st.selectbox.return_value = "Exercise 4.3"
        st.button.return_value = True
        with patch("optimization_solver.learning.unit4.GraphWorkspace") as graph:
            UnitFourLab().render(st)
            _, p, r, key = graph.return_value.render.call_args.args
            self.assertEqual(p.goal, "max")
            self.assertAlmostEqual(r.value, 25)
            self.assertNotIn("u4_geo_model", st.session_state)
