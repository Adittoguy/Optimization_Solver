"""Cross-unit presentation, textbook examples and state regression tests."""

import unittest
from unittest.mock import Mock
from contextlib import nullcontext
from app import EXAMPLES, render_solver
from optimization_solver.learning.unit2 import UnitTwoLab
from optimization_solver.learning.gradient_dashboard import GradientDashboard
from optimization_solver.learning.gradient_solver import GradientSolver
from optimization_solver.engine import OptimizationEngine
from optimization_solver.interactive_visualization import InteractiveVisualizer


class HarmonizationTests(unittest.TestCase):
    """Verify real numerical results and mocked workspace rendering."""

    # // Function Name : test_demos
    # // Description   : Check all nine recorded demonstrations and their plots.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_demos(self):
        """Render each method and serialize its first and final history plots."""
        for method in UnitTwoLab.TOPICS:
            with self.subTest(method=method):
                st = Mock()
                st.selectbox.return_value = method
                st.slider.return_value = 1
                UnitTwoLab().render(st, "Learn the Methods", EXAMPLES)
                st.warning.assert_not_called()
                run = OptimizationEngine().solve(EXAMPLES[method])
                calls = st.plotly_chart.call_args_list
                expected = ["u2_demo_chart"]
                if run.analysis.method in ("newton_raphson", "bisection", "secant"):
                    expected.append("u2_demo_derivative")
                self.assertEqual([call.kwargs["key"] for call in calls], expected)
                for call in calls:
                    call.args[0].to_json()
                visual = InteractiveVisualizer(run)
                visual.primary_figure(len(run.result.iterations)).to_json()
                visual.figure(len(run.result.iterations)).to_json()

    # // Function Name : test_exercises
    # // Description   : Execute every solver-ready exercise.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_exercises(self):
        """Check all numerical exercise inputs against the unchanged engine."""
        for title, (question, note) in UnitTwoLab.EXERCISES.items():
            with self.subTest(title=title):
                run = OptimizationEngine().solve(question)
                self.assertTrue(run.result.converged, run.result.message)
        # The library now displays one selected exercise and worked example at a time.
        # Verify every original question is still selectable and loads the exact input.
        titles = tuple(UnitTwoLab.EXERCISES)
        examples = tuple(EXAMPLES)
        for index in range(max(len(titles), len(examples))):
            exercise_index = index % len(titles)
            example_index = index % len(examples)
            st = Mock()
            st.radio.return_value = "Choose"
            st.selectbox.side_effect = [titles[exercise_index], examples[example_index]]
            UnitTwoLab().exercises(st, EXAMPLES)
            self.assertEqual(st.button.call_count, 2)
            calls = st.button.call_args_list
            self.assertEqual(calls[0].kwargs["key"], f"u2_ex_load_{exercise_index}")
            self.assertEqual(
                calls[0].kwargs["args"][1], UnitTwoLab.EXERCISES[titles[exercise_index]][0]
            )
            self.assertEqual(calls[1].kwargs["key"], f"u2_worked_load_{example_index}")
            self.assertEqual(calls[1].kwargs["args"][1], EXAMPLES[examples[example_index]])
            st.expander.assert_not_called()

    # // Function Name : test_load
    # // Description   : Verify callback queues input and switches workspace.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_load(self):
        """Check pending question consumption before solver widgets are created."""
        st = Mock()
        st.session_state = State()
        st.session_state.update(completed="old", comparison="old", function_profile="old")
        q = UnitTwoLab.EXERCISES["2.10 Projectile — secant"][0]
        UnitTwoLab().load(st, q)
        st.radio.side_effect = ["Numerical Solver", "Natural language"]
        st.sidebar.button.return_value = False
        st.button.return_value = False
        st.text_area.return_value = q
        st.sidebar.slider.return_value = 6
        render_solver(st)
        st.title.assert_called_once_with("Single Variable Optimization Methods")
        for call in st.caption.call_args_list:
            self.assertNotIn("Aditya Bhaskar Sanap", str(call))
            self.assertNotIn("M.Tech AIOM", str(call))
            self.assertNotIn("OPtimization methods", str(call))
        self.assertEqual(st.session_state["question"], q)
        self.assertEqual(st.session_state["input_mode"], "Natural language")
        self.assertNotIn("u2_pending_question", st.session_state)
        self.assertNotIn("completed", st.session_state)

    # // Function Name : test_tabs
    # // Description   : Check tab order, exports and zero-update results.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_tabs(self):
        """Verify both methods, graph toggles and maximization presentation."""
        solver = GradientSolver()
        for q in [
            list(solver.EXAMPLES.values())[2],
            "Maximize 5-x1^2-x2^2 with initial point (1,1)",
        ]:
            for graphs in (False, True):
                for method in solver.METHODS:
                    st = Mock()
                    st.columns.side_effect = lambda n: [Mock() for _ in range(n)]
                    st.tabs.side_effect = lambda labels: [nullcontext() for _ in labels]
                    st.expander.side_effect = lambda *a, **kw: nullcontext()
                    st.selectbox.return_value = 0
                    request = solver.parse(q)
                    p, r, sign = solver.solve(request, method)
                    GradientDashboard().result(
                        st, solver, request, method, p, r, sign, graphs, "test"
                    )
                    st.tabs.assert_called_once_with(
                        ["Analysis", "Iterations", "Graphs", "Downloads"]
                    )
                    self.assertEqual(st.download_button.call_count, 3 if graphs else 2)
                    st.expander.assert_not_called()
                    for call in st.plotly_chart.call_args_list:
                        call.args[0].to_json()


class State(dict):
    """Minimal attribute-compatible state fixture."""

    # // Function Name : __getattr__
    # // Description   : Read an existing state key.
    # // Input         : self, key
    # // Output        : State value
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def __getattr__(self, key):
        """Read a key as an attribute."""
        if key not in self:
            raise AttributeError(key)
        return self[key]

    # // Function Name : __setattr__
    # // Description   : Assign a state key.
    # // Input         : self, key, value
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def __setattr__(self, key, value):
        """Write a key as an attribute."""
        self[key] = value
