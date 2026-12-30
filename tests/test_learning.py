"""Tests for the Unit 1 foundation and sidebar dispatch."""

import unittest
from unittest.mock import Mock, patch
from optimization_solver.learning.navigation import UnitNavigation
from optimization_solver.learning.unit1 import UnitOneLab


class LearningTests(unittest.TestCase):
    """Verify navigation and introductory mathematics without a browser."""

    # // Function Name : test_routing
    # // Description   : Verify mutually exclusive unit dispatch and state retention.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_routing(self):
        """Route both units without clearing the saved question."""
        st = Mock()
        st.session_state = {"question": "saved", "u1_point": 2.0}
        solver = Mock()
        with (
            patch(
                "optimization_solver.question_assistant.QuestionAssistant.configured",
                return_value=False,
            ),
            patch("optimization_solver.learning.navigation.UnitOneLab") as lab,
        ):
            st.sidebar.radio.return_value = UnitNavigation.UNITS[0]
            UnitNavigation().render(st, solver)
            lab.return_value.render.assert_called_once_with(st)
            solver.assert_not_called()
            st.sidebar.radio.return_value = UnitNavigation.UNITS[1]
            UnitNavigation().render(st, solver)
            solver.assert_called_once_with(st)
            self.assertEqual(st.session_state["question"], "saved")

    # // Function Name : test_quadratic
    # // Description   : Verify plot samples and selected objective.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_quadratic(self):
        """Check the exact minimum and selected point for multiple centers."""
        for center, point in [(-4, 5), (0, 0), (4, -5), (1.25, 2)]:
            fig = UnitOneLab().figure(center, point)
            self.assertEqual(len(fig.data[0].x), 301)
            self.assertEqual(fig.data[1].x[0], center)
            self.assertEqual(fig.data[1].y[0], 0)
            self.assertEqual(fig.data[2].y[0], (point - center) ** 2)
