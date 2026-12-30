"""Unit 3 foundation tests."""

import unittest
from unittest.mock import Mock, patch
from optimization_solver.learning.navigation import UnitNavigation
from optimization_solver.learning.unit3 import UnitThreeLab
from optimization_solver.learning.unit3_content import TOPICS, EXERCISES, TABLE_COLUMNS


class UnitThreeTests(unittest.TestCase):
    """Check chapter coverage and routing."""

    # // Function Name : test_content
    # // Description   : Verify section and exercise coverage.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_content(self):
        """Verify step counts and table columns."""
        self.assertEqual(len(TOPICS), 6)
        self.assertEqual(len(EXERCISES), 11)
        self.assertEqual(len(TABLE_COLUMNS), 9)
        self.assertEqual([len(v[3]) for v in TOPICS.values()], [5, 4, 4, 6, 8, 0])

    # // Function Name : test_route
    # // Description   : Verify Unit 3 dispatch.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_route(self):
        """Ensure Unit 2 is not invoked on Unit 3."""
        st = Mock()
        st.session_state = {"u3_topic": "Exercise 3"}
        st.sidebar.radio.return_value = UnitNavigation.UNITS[2]
        solver = Mock()
        with (
            patch(
                "optimization_solver.question_assistant.QuestionAssistant.configured",
                return_value=False,
            ),
            patch("optimization_solver.learning.navigation.UnitThreeLab") as lab,
        ):
            UnitNavigation().render(st, solver)
            lab.return_value.render.assert_called_once_with(st)
        solver.assert_not_called()
        self.assertEqual(st.session_state["u3_topic"], "Exercise 3")

    # // Function Name : test_render
    # // Description   : Smoke test every topic using a mock UI.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_render(self):
        """Exercise every chapter rendering branch."""
        for topic in TOPICS:
            st = Mock()
            st.selectbox.return_value = topic
            st.radio.return_value = "Learn the Methods"
            st.expander.return_value.__enter__ = Mock()
            st.expander.return_value.__exit__ = Mock(return_value=False)
            with patch("optimization_solver.learning.unit3.GradientLabs"):
                UnitThreeLab().render(st)
            st.subheader.assert_called_once_with(topic)
