"""Sidebar routing for the learning lab and numerical solver."""
from .unit1 import UnitOneLab


class UnitNavigation:
    """Dispatch only the selected unit and retain widget state across switches."""

    UNITS = ('Unit 1 — Introduction to Optimization', 'Unit 2 — Numerical Solver')

    # //////////////////////////////////////////////////////////////
    # // Function Name : render
    # // Description   : Route the selected unit and preserve its widget state.
    # // Input         : self, st, render_solver
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    # //////////////////////////////////////////////////////////////
    def render(self, st, render_solver):
        """Keep the existing solver as the default landing page."""
        # Streamlit removes widget state when widgets are not rendered.
        # Detach existing keyed widgets from cleanup before changing pages.
        for key in list(st.session_state.keys()):
            if key in ('question', 'input_mode', 'u1_center', 'u1_point') or key.startswith(('selected_', 'compare_')):
                st.session_state[key] = st.session_state[key]
        st.sidebar.header('Optimization Solver')
        unit = st.sidebar.radio('Select unit', self.UNITS, index=1, key='nav_unit')
        st.sidebar.divider()
        if unit == self.UNITS[0]:
            UnitOneLab().render(st)
        else:
            render_solver(st)
