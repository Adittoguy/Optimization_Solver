"""Regression tests for local recommendation ranking and source-first graphs."""

import json
import os
from pathlib import Path
import unittest
from unittest.mock import MagicMock, patch

import numpy as np

from app import EXAMPLES
from optimization_solver.engine import OptimizationEngine
from optimization_solver.interactive_visualization import InteractiveVisualizer
from optimization_solver.learning.gradient import GradientProblem
from optimization_solver.learning.gradient_labs import GradientLabs
from optimization_solver.learning.labs import VisualLabs
from optimization_solver.learning.navigation import UnitNavigation
from optimization_solver.learning.unit5 import UnitFiveLab
from optimization_solver.linear_programming import LinearProgram, SimplexSolver
from optimization_solver.lp_integration import LPIntegration
from optimization_solver.question_assistant import QuestionAssistant
from optimization_solver.recommendation import MethodIntent, RecommendationEngine
from optimization_solver.workspace_ui import WorkspaceUI


class RankAndGraphPriorityTests(unittest.TestCase):
    """Check mathematical priority independently from provider responses."""

    QUESTION = "Minimize f(x)=x^2+128/x over [2,6] with tolerance 0.01"
    EXPECTED = ("bisection", "golden_section", "interval_halving")

    # // Function Name : test_local_ranking
    # // Description   : Check the disputed question, midpoint evidence and restrictions.
    # // Author        : Aditya Bhaskar Sanap
    def test_local_ranking(self):
        engine = RecommendationEngine()
        rows = engine.ranked(self.QUESTION)
        self.assertEqual(tuple(row.method for row in rows), self.EXPECTED)
        self.assertIn("First midpoint x = 4", rows[0].reason)
        result = OptimizationEngine().solve(self.QUESTION, method_override="bisection").result
        self.assertEqual(len(result.iterations), 1)
        self.assertAlmostEqual(result.objective_value, 48.0)
        rows = engine.ranked(self.QUESTION, original_question="Solve without using derivatives")
        self.assertEqual(tuple(row.method for row in rows), self.EXPECTED[1:])

    # // Function Name : test_requested_method
    # // Description   : Distinguish actual user instructions from model-inserted requests.
    # // Author        : Aditya Bhaskar Sanap
    def test_requested_method(self):
        engine = RecommendationEngine()
        proposed = self.QUESTION + " using Golden Section"
        rows = engine.ranked(proposed, original_question="Find the optimum")
        self.assertEqual(tuple(row.method for row in rows), self.EXPECTED)
        rows = engine.ranked(proposed, original_question="Use Golden Section to solve this.")
        self.assertEqual(rows[0].method, "golden_section")
        rows = engine.ranked(self.QUESTION + " using Newton-Raphson")
        self.assertNotIn("newton_raphson", [row.method for row in rows])
        self.assertEqual(MethodIntent.requested("Solve by the Simplex method", 4), "Simplex")

    # // Function Name : test_local_workspace_order
    # // Description   : Keep invalid methods excluded and honor eligible explicit requests.
    # // Author        : Aditya Bhaskar Sanap
    def test_local_workspace_order(self):
        st = MagicMock()
        rows = [
            {"Method": "Simplex", "Status": "Recommended"},
            {"Method": "Graphical optimization", "Status": "Applicable"},
            {"Method": "Other", "Status": "Not applicable"},
        ]
        self.assertEqual(
            WorkspaceUI.recommendations(st, rows), ("Simplex", "Graphical optimization")
        )
        self.assertEqual(
            WorkspaceUI.recommendations(st, rows, ("Graphical optimization", "Other")),
            ("Graphical optimization", "Simplex"),
        )

    # // Function Name : test_source_method_figures
    # // Description   : Validate the first plot against Figures 2.9–2.11.
    # // Author        : Aditya Bhaskar Sanap
    def test_source_method_figures(self):
        for name in ("Newton-Raphson", "Bisection", "Secant"):
            with self.subTest(name=name):
                run = OptimizationEngine().solve(EXAMPLES[name])
                visual = InteractiveVisualizer(run)
                before = repr(run.result.iterations)
                for step in (1, len(run.result.iterations)):
                    figure = visual.primary_figure(step)
                    trace_names = [trace.name for trace in figure.data]
                    self.assertIn("f(x)", trace_names)
                    if name == "Secant":
                        self.assertIn("Recorded derivative secants", trace_names)
                        self.assertIn("f′(x)", trace_names)
                    else:
                        self.assertEqual(figure.data[0].name, "f(x)")
                    if name == "Bisection":
                        self.assertIn("Recorded interval endpoints", trace_names)
                    self.assertEqual(visual.figure(step).data[0].name, "f′(x)")
                    self.assertTrue(figure.to_json())
                self.assertEqual(before, repr(run.result.iterations))

    # // Function Name : test_unit1_order
    # // Description   : Keep source design geometry before supplementary curves.
    # // Author        : Aditya Bhaskar Sanap
    def test_unit1_order(self):
        st = MagicMock()
        st.slider.side_effect = lambda label, lo, hi, value, **kw: value
        VisualLabs().box(st)
        keys = [call.kwargs["key"] for call in st.plotly_chart.call_args_list]
        self.assertEqual(keys, ["u1_chart_box_net", "u1_box3d", "u1_chart_box"])
        st.reset_mock()
        VisualLabs().aquarium(st)
        self.assertEqual(
            [call.kwargs["key"] for call in st.plotly_chart.call_args_list],
            ["u1_chart_aquarium3d", "u1_chart_aquarium"],
        )
        st.reset_mock()
        st.radio.return_value = "Discrete"
        st.select_slider.return_value = 1.62
        VisualLabs().variables(st)
        calls = st.plotly_chart.call_args_list
        self.assertEqual(calls[0].kwargs["key"], "u1_chart_truss_geometry")
        self.assertEqual(len(calls[0].args[0].data[0].x), 30)
        self.assertEqual(len(calls[1].args[0].data[0].x), 42)

    # // Function Name : test_gradient_order
    # // Description   : Follow the surface/contour order of each reference method.
    # // Author        : Aditya Bhaskar Sanap
    def test_gradient_order(self):
        for contour_first in (False, True):
            st = MagicMock()
            GradientLabs().plots(
                st,
                GradientProblem("3*x1^2+x2^2", 2),
                [(4, 4), (0, 0)],
                "check",
                contour_first=contour_first,
            )
            keys = [call.kwargs["key"] for call in st.plotly_chart.call_args_list]
            expected = ["check_surface", "check_contour"]
            self.assertEqual(keys, expected[::-1] if contour_first else expected)

    # // Function Name : test_simplex_path
    # // Description   : Verify the path is recovered from genuine Phase II bases.
    # // Author        : Aditya Bhaskar Sanap
    def test_simplex_path(self):
        model = LinearProgram([4, 1], [[2, 1], [7, 1]], [20, 49], ["<=", "<="])
        result = SimplexSolver().solve(model)
        problem = LPIntegration.graph_problem(model)
        points = UnitFiveLab.simplex_path(problem, result)
        self.assertTrue(len(points) >= 2)
        self.assertEqual(points[0], (0.0, 0.0))
        np.testing.assert_allclose(points[-1], result["point"])
        self.assertTrue(all(problem.feasible(point) for point in points))
        st = MagicMock()
        st.columns.return_value = [MagicMock(), MagicMock()]
        st.number_input.return_value = 0.0
        UnitFiveLab().render_geometry(st, model, result)
        figure = st.plotly_chart.call_args.args[0]
        path = next(trace for trace in figure.data if trace.name == "Simplex corner path")
        np.testing.assert_allclose(np.column_stack((path.x, path.y)), points)

    # // Function Name : test_ai_order_independence
    # // Description   : Run the full Streamlit workflow with contradictory AI suggestions.
    # // Author        : Aditya Bhaskar Sanap
    def test_ai_order_independence(self):
        from streamlit.testing.v1 import AppTest

        cases = [
            ["golden_section", "interval_halving", "bisection"],
            ["secant", "golden_section", "bisection"],
        ]
        for suggestions in cases:
            payload = {"question": self.QUESTION, "methods": suggestions, "missing": []}
            with patch.dict(os.environ, {"OM_LLM_API_KEY": "test", "OM_LLM_MODEL": "mock"}):
                with patch.object(
                    QuestionAssistant, "_request", return_value=json.dumps(payload)
                ):
                    app = AppTest.from_file(
                        str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60
                    ).run()
                    app.sidebar.radio(key="nav_unit").set_value(UnitNavigation.UNITS[1]).run()
                    app.text_area(key="question").set_value(
                        "Find the minimum of the given function"
                    ).run()
                    app.button(key="u2_ai_understand").click().run()
                    next(
                        w for w in app.checkbox if w.label.startswith("I have checked")
                    ).check().run()
                    app.button(key="u2_analyze").click().run()
                    method = next(w for w in app.selectbox if w.label == "Method to solve")
                    self.assertEqual(
                        method.options,
                        ["Bisection", "Golden Section Search", "Interval Halving"],
                    )
                    app.button(key="u2_solve").click().run()
                    self.assertFalse(app.exception)
                    self.assertEqual(
                        app.session_state["completed"][2][0].analysis.method, "bisection"
                    )

    # // Function Name : test_cross_unit_ranking_and_graphs
    # // Description   : Verify local ranking and first chart on routed Units 3–5.
    # // Author        : Aditya Bhaskar Sanap
    def test_cross_unit_ranking_and_graphs(self):
        from streamlit.testing.v1 import AppTest

        lp = "Maximize 4*x1+x2\nSubject to\n2*x1+x2<=20\n7*x1+x2<=49\nx1,x2>=0"
        cases = [
            (
                3,
                "Minimize f(x)=x1^2+2*x2^2 with initial point (4,4) and accuracy 0.01",
                ["Steepest Descent Method", "Conjugate Gradient Method"],
                "Conjugate Gradient Method",
                ["u3_result_0_contour", "u3_result_0_surface", "u3_result_0_progress"],
            ),
            (
                4,
                lp,
                ["Simplex", "Graphical optimization"],
                "Graphical optimization",
                ["u4_geo_1_plot"],
            ),
            (
                5,
                lp,
                ["Graphical optimization", "Simplex"],
                "Simplex",
                ["u5_geo_plot", "u5_history"],
            ),
        ]
        for unit, question, suggestions, expected, charts in cases:
            with self.subTest(unit=unit):
                payload = {
                    "unit": unit,
                    "question": question,
                    "methods": suggestions,
                    "missing": [],
                }
                with patch.dict(os.environ, {"OM_LLM_API_KEY": "test", "OM_LLM_MODEL": "mock"}):
                    with patch.object(
                        QuestionAssistant, "_request", return_value=json.dumps(payload)
                    ):
                        app = AppTest.from_file(
                            str(Path(__file__).resolve().parents[1] / "app.py"),
                            default_timeout=60,
                        ).run()
                        app.sidebar.text_area(key="om_global_question").set_value(
                            "Optimize the given model"
                        ).run()
                        app.sidebar.button(key="om_global_interpret").click().run()
                        app.sidebar.button(key="om_global_open").click().run()
                        if unit == 3:
                            app.button(key="u3_analyze").click().run()
                        self.assertFalse(app.exception)
                        method = next(w for w in app.selectbox if w.label == "Method to solve")
                        self.assertEqual(method.options[0], expected)
                        app.button(key=f"u{unit}_solve").click().run()
                        self.assertFalse(app.exception)
                        actual = [chart.proto.id for chart in app.get("plotly_chart")]
                        self.assertEqual(len(actual), len(charts))
                        for identifier, key in zip(actual, charts):
                            self.assertTrue(identifier.endswith("-" + key), identifier)


if __name__ == "__main__":
    unittest.main()
