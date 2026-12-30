"""Sidebar routing for the learning lab and numerical solver."""

from .unit1 import UnitOneLab
from ..question_assistant import AssistantPanel
from .unit3 import UnitThreeLab
from .unit4 import UnitFourLab
from .unit5 import UnitFiveLab


class UnitNavigation:
    """Dispatch only the selected unit and retain widget state across switches."""

    UNITS = (
        "Introduction to Optimization",
        "Single Variable Optimization Methods",
        "Gradient-Based Methods for Nonlinear Problems",
        "Graphical Optimization",
        "Linear Programming Methods",
    )

    # //////////////////////////////////////////////////////////////
    # // Function Name : render
    # // Description   : Route the selected unit and preserve its widget state.
    # // Input         : self, st, render_solver
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    # //////////////////////////////////////////////////////////////
    def render(self, st, render_solver):
        """Open Unit 1 by default and retain the selected unit on reruns."""
        # Streamlit removes widget state when widgets are not rendered.
        # Preserve only known writable inputs; button/chart/download state must
        # never be reassigned. Other controls use normal widget lifecycle.
        for key in list(st.session_state.keys()):
            if key in (
                "question",
                "input_mode",
                "u1_center",
                "u1_point",
                "u3_question",
                "u3_input",
            ) or key.startswith(("selected_", "compare_")):
                st.session_state[key] = st.session_state[key]
        st.sidebar.header("Optimization Solver")
        pending = st.session_state.pop("om_pending_route", None)
        if pending is not None:
            AssistantPanel.apply_route(st, self.UNITS, pending)
        AssistantPanel.route(st, self.UNITS)
        unit = st.sidebar.radio("Select unit", self.UNITS, index=0, key="nav_unit")
        st.sidebar.divider()
        if unit == self.UNITS[0]:
            UnitOneLab().render(st)
        elif unit == self.UNITS[2]:
            UnitThreeLab().render(st)
        elif unit == self.UNITS[3]:
            UnitFourLab().render(st)
        elif unit == self.UNITS[4]:
            UnitFiveLab().render(st)
        else:
            render_solver(st)
