"""Regression for read-only Streamlit widget state."""

import unittest
from unittest.mock import MagicMock, Mock, patch
from optimization_solver.learning.navigation import UnitNavigation


class GuardedState(dict):
    """Reject writes to transient widgets, as Streamlit does."""

    # // Function Name : __setitem__
    # // Description   : Reject transient widget assignments.
    # // Input         : self, key, value
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def __setitem__(self, key, value):
        """Allow only the explicitly persistent input keys in this fixture."""
        if key not in (
            "question",
            "input_mode",
            "u1_center",
            "u1_point",
            "u3_question",
            "u3_input",
            "selected_example",
            "compare_example",
        ):
            raise AssertionError(f"Unexpected widget assignment: {key}")
        super().__setitem__(key, value)


class NavigationStateTests(unittest.TestCase):
    """Exercise navigation with previously rendered transient widgets."""

    # // Function Name : test_transient_widgets
    # // Description   : Ensure navigation never writes transient widget keys.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_transient_widgets(self):
        """Simulate reruns and switches with button and slider state present."""
        st = Mock()
        st.session_state = GuardedState(
            u3_solver_load=False,
            u3_analyze=True,
            u3_solve=False,
            u3_result_0_csv=False,
            u3_result_0_xlsx=False,
            u3_result_0_html=False,
            u3_intro_point=2.0,
            u3_intro_chart={},
            u1_chart_chord={},
            u3_question="saved",
            u3_input="Natural language",
            question="unit 2",
            u1_center=1.0,
            u3_completed=("saved",),
        )
        with (
            patch(
                "optimization_solver.question_assistant.QuestionAssistant.configured",
                return_value=False,
            ),
            patch("optimization_solver.learning.navigation.UnitThreeLab"),
            patch("optimization_solver.learning.navigation.UnitOneLab"),
        ):
            for unit in (*UnitNavigation.UNITS, UnitNavigation.UNITS[2]):
                st.sidebar.radio.return_value = unit
                UnitNavigation().render(st, Mock())
        self.assertEqual(st.session_state["u3_question"], "saved")
        self.assertEqual(st.session_state["u3_completed"], ("saved",))

    # // Function Name : test_configured_and_unconfigured_navigation
    # // Description   : Verify that both assistant configurations retain navigation and never contact a provider on render.
    # // Author        : Aditya Bhaskar Sanap
    def test_configured_and_unconfigured_navigation(self):
        from optimization_solver.question_assistant import QuestionAssistant

        for configured in (False, True):
            with self.subTest(configured=configured):
                st = Mock()
                st.session_state = {"question": "saved"}
                st.sidebar.expander.return_value = MagicMock()
                st.text_area.return_value = ""
                st.button.return_value = False
                st.sidebar.radio.return_value = UnitNavigation.UNITS[1]
                solver = Mock()
                with (
                    patch.object(QuestionAssistant, "configured", return_value=configured),
                    patch.object(QuestionAssistant, "interpret") as interpret,
                ):
                    UnitNavigation().render(st, solver)
                solver.assert_called_once_with(st)
                interpret.assert_not_called()
                self.assertEqual(st.session_state["question"], "saved")
                if configured:
                    st.sidebar.expander.assert_called_once_with("Question assistant")
                else:
                    st.sidebar.expander.assert_not_called()
