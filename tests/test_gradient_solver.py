"""Batch 2 integration and numerical tests."""

import unittest
from unittest.mock import Mock
from contextlib import nullcontext
import io
import sympy as sp
import openpyxl
from optimization_solver.learning.gradient_solver import GradientSolver
from optimization_solver.learning.gradient_dashboard import GradientDashboard
from optimization_solver.learning.unit3 import UnitThreeLab


class SolverTests(unittest.TestCase):
    """Verify the solver-first workflow and textbook examples."""

    # // Function Name : test_quadratics
    # // Description   : Verify exact two-step conjugate convergence and recurrence.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_quadratics(self):
        """Verify exact two-step conjugate convergence and recurrence."""
        s = GradientSolver()
        for q, expected in zip(list(s.EXAMPLES.values())[:2], [-8, 0]):
            p, r, sign = s.solve(s.parse(q), s.METHODS[1])
            self.assertTrue(r["converged"])
            self.assertEqual(len(r["rows"]), 2)
            self.assertEqual(r["value"], expected)
            a, b = r["rows"]
            self.assertEqual(b["direction"], -b["gradient"] + b["beta"] * a["direction"])
            self.assertEqual(
                a["direction"].dot(sp.hessian(p.expression, p.variables) * b["direction"]), 0
            )
            self.assertEqual(b["residual"], 0)

    # // Function Name : test_exercises
    # // Description   : Check early stopping and all four-update comparisons.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_exercises(self):
        """Check early stopping and all four-update comparisons."""
        s = GradientSolver()
        for q, count in zip(list(s.EXAMPLES.values())[2:], [0, 1, 4, 4]):
            for m in s.METHODS:
                p, r, sign = s.solve(s.parse(q), m)
                self.assertEqual(len(r["rows"]), count)
                self.assertEqual(r["converged"], count < 4)
                for row in r["rows"]:
                    self.assertLess(float(row["value"]), float(p.value(row["point"])))
                    self.assertAlmostEqual(float(row["residual"]), 0, places=6)

    # // Function Name : test_parser
    # // Description   : Reject unsupported constraints, syntax and parameters.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_parser(self):
        """Reject unsupported constraints, syntax and parameters."""
        s = GradientSolver()
        q = next(iter(s.EXAMPLES.values()))
        for tail in [" subject to x1>=0", " and accuracy 0.2", " for 101 iterations"]:
            with self.assertRaises(ValueError):
                s.parse(q + tail)
        with self.assertRaises(ValueError):
            s.parse("Minimize sin(x1) with initial point (1)")

    # // Function Name : test_maximum
    # // Description   : Verify explicit maximization transformation and table sign.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_maximum(self):
        """Verify explicit maximization transformation and table sign."""
        s = GradientSolver()
        req = s.parse("Maximize 5-x1^2-x2^2 with initial point (1,1)")
        p, r, sign = s.solve(req, s.METHODS[1])
        self.assertEqual(sign, -1)
        self.assertEqual(sign * r["value"], 5)
        self.assertEqual(s.table(r, sign).iloc[-1, -1], 5)

    # // Function Name : test_recommendations
    # // Description   : Check convex quadratic and nonconvex conditional statuses.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_recommendations(self):
        """Check convex quadratic and nonconvex conditional statuses."""
        s = GradientSolver()
        qs = list(s.EXAMPLES.values())
        self.assertEqual(
            [r["Status"] for r in s.analyze(s.parse(qs[0]))[1]], ["Applicable", "Recommended"]
        )
        self.assertEqual(
            [r["Status"] for r in s.analyze(s.parse(qs[-1]))[1]], ["Conditional", "Conditional"]
        )

    # // Function Name : test_dashboard
    # // Description   : Simulate complete comparison, serialize figures and verify Excel exports.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_dashboard(self):
        """Simulate complete comparison, serialize figures and verify Excel exports."""
        st = Mock()
        st.columns.side_effect = lambda n: [Mock() for _ in range(n)]
        st.tabs.side_effect = lambda labels: [nullcontext() for _ in labels]
        st.expander.side_effect = lambda *a, **kw: nullcontext()
        st.session_state = {}
        st.sidebar.selectbox.side_effect = lambda label, options, **kw: options[0]
        st.sidebar.button.return_value = False
        st.sidebar.checkbox.return_value = True
        st.radio.return_value = "Natural language"
        st.text_area.side_effect = lambda *a, **kw: st.session_state[kw["key"]]
        st.button.side_effect = lambda label, **kw: label in (
            "Analyze and recommend methods",
            "Compare selected methods",
        )
        st.selectbox.side_effect = lambda label, options, **kw: options[0]
        st.multiselect.side_effect = lambda label, options, **kw: options
        GradientDashboard().render(st)
        st.error.assert_not_called()
        self.assertEqual(len(st.session_state["u3_completed"][2]), 2)
        self.assertEqual(st.plotly_chart.call_count, 7)
        for call in st.plotly_chart.call_args_list:
            call.args[0].to_json()
        keys = [
            c.kwargs["key"]
            for c in st.plotly_chart.call_args_list
            + st.download_button.call_args_list
            + st.selectbox.call_args_list
        ]
        self.assertEqual(len(keys), len(set(keys)))
        for call in st.download_button.call_args_list:
            if call.kwargs["file_name"].endswith(".xlsx"):
                book = openpyxl.load_workbook(io.BytesIO(call.args[1]))
                self.assertEqual(book.active.max_column, 9)

    # // Function Name : test_exercise_ui
    # // Description   : Render all exercise content and five quiz items.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_exercise_ui(self):
        """Render all exercise content and five quiz items."""
        st = Mock()
        st.radio.side_effect = ["Examples & Exercises"] + ["True"] * 5
        st.expander.return_value.__enter__ = Mock()
        st.expander.return_value.__exit__ = Mock(return_value=False)
        UnitThreeLab().render(st)
        self.assertEqual(st.radio.call_count, 6)
        self.assertEqual(st.code.call_count, 6)
