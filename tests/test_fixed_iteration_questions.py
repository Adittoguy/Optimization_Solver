"""Fixed iteration exercises must run without inventing a convergence tolerance."""

import json
import os
from pathlib import Path
import unittest
from unittest.mock import MagicMock, patch

from optimization_solver.analyzer import OptimizationAnalyzer, QuestionParameters
from optimization_solver.engine import OptimizationEngine
from optimization_solver.interactive_visualization import InteractiveVisualizer
from optimization_solver.learning.navigation import UnitNavigation
from optimization_solver.methods.newton_raphson import NewtonRaphson
from optimization_solver.question_assistant import QuestionAssistant
from optimization_solver.recommendation import RecommendationEngine
from optimization_solver.reporting import IterationReporter
from optimization_solver.worked_steps import WorkedSteps


class FixedIterationTests(unittest.TestCase):
    """Exercise parser, recommendation, actual updates and presentation."""

    QUESTION = (
        "approximate the local maximum of the function f(x) = 2x^3 - 9x^2 + 12x + 1 "
        "starting from an initial guess of (x_0 = 0.5), performing three iterations  "
        "recommend the most suitable optimization method"
    )
    NORMALIZED = "Maximize f(x)=2*x^3-9*x^2+12*x+1 with initial guess 0.5 for 3 iterations"

    # // Function Name : test_reported_question
    # // Description   : Check the exact reported exercise and every recorded Newton update.
    # // Author        : Aditya Bhaskar Sanap
    def test_reported_question(self):
        analysis = OptimizationAnalyzer().analyze(self.QUESTION)
        self.assertTrue(analysis.ready)
        self.assertEqual(analysis.goal, "maximize")
        self.assertEqual(
            analysis.parameters, {"initial": 0.5, "max_iterations": 3, "tolerance": None}
        )
        self.assertEqual(
            [row.method for row in RecommendationEngine().ranked(self.QUESTION)],
            ["newton_raphson"],
        )
        run = OptimizationEngine().solve(self.QUESTION)
        result = run.result
        expected = [0.875, 0.9875, 0.9998475609756098]
        self.assertEqual(len(result.iterations), 3)
        for index, (row, x) in enumerate(zip(result.iterations, expected)):
            self.assertEqual(row["iteration"], index + 1)
            self.assertAlmostEqual(row["next_x"], x)
            self.assertAlmostEqual(row["next_fx"], 2 * x**3 - 9 * x**2 + 12 * x + 1)
        self.assertAlmostEqual(result.solution[0], expected[-1])
        self.assertAlmostEqual(result.objective_value, 5.999999930279947)
        self.assertAlmostEqual(result.iterations[0]["first_derivative"], 4.5)
        self.assertAlmostEqual(result.iterations[0]["second_derivative"], -12)
        self.assertFalse(result.converged)
        self.assertIn("Completed 3 requested Newton updates", result.message)
        st = MagicMock()
        WorkedSteps.single_variable(st, run)
        self.assertIn("0.875", " ".join(str(c.args) for c in st.latex.call_args_list))
        self.assertIn("next_x", result.iterations[0])
        table = IterationReporter(result).table()
        self.assertEqual(len(table), 3)
        visual = InteractiveVisualizer(run)
        self.assertAlmostEqual(
            visual.convergence_figure().data[0].y[-1], result.objective_value
        )
        self.assertTrue(visual.primary_figure(3).to_json())

    # // Function Name : test_parameter_variants
    # // Description   : Parse natural-language and structured count/initial-value spellings.
    # // Author        : Aditya Bhaskar Sanap
    def test_parameter_variants(self):
        for value in ("(x_0 = 0.5)", "(0.5)", "0.5"):
            for count in (
                "for three iterations",
                "for 3 iterations",
                "maximum iterations 3",
                "max_iterations=3",
            ):
                with self.subTest(value=value, count=count):
                    analysis = OptimizationAnalyzer().analyze(
                        f"Minimize f(x)=x^4+x^2 with initial guess {value} {count}"
                    )
                    self.assertTrue(analysis.ready)
                    self.assertEqual(analysis.goal, "minimize")
                    self.assertEqual(analysis.parameters["initial"], 0.5)
                    self.assertEqual(analysis.parameters["max_iterations"], 3)
        self.assertEqual(
            QuestionParameters.iteration_budget("perform twenty-one iterations"), 21
        )
        for count in ("0", "-3", "2.5"):
            question = self.NORMALIZED.replace("3 iterations", f"{count} iterations")
            with self.subTest(count=count):
                self.assertFalse(OptimizationAnalyzer().analyze(question).ready)
                self.assertFalse(RecommendationEngine().ranked(question))
        with self.assertRaises(ValueError):
            QuestionParameters.iteration_budget("3 iterations, maximum iterations 4")

    # // Function Name : test_other_count_only_methods
    # // Description   : Verify finite updates and worked steps for all supported scalar methods.
    # // Author        : Aditya Bhaskar Sanap
    def test_other_count_only_methods(self):
        for method in ("Bisection", "Secant", "Golden Section", "Interval Halving"):
            with self.subTest(method=method):
                question = f"Minimize f(x)=x^2+54/x over [2,5] using {method} for 3 iterations"
                run = OptimizationEngine().solve(question)
                self.assertEqual(len(run.result.iterations), 3)
                self.assertIsNone(run.analysis.parameters["tolerance"])
                self.assertFalse(run.result.converged)
                WorkedSteps.single_variable(MagicMock(), run)

    # // Function Name : test_early_stop_and_missing_required_inputs
    # // Description   : Reject unsafe updates and keep required direct-search controls.
    # // Author        : Aditya Bhaskar Sanap
    def test_early_stop_and_missing_required_inputs(self):
        solver = NewtonRaphson()
        exact = solver.solve(expression="x^2", initial=0, tolerance=None, max_iterations=3)
        self.assertTrue(exact.converged)
        self.assertEqual(len(exact.iterations), 0)
        zero = solver.solve(expression="x^3+x", initial=0, tolerance=None, max_iterations=3)
        self.assertFalse(zero.converged)
        self.assertIn("Zero curvature", zero.message)
        analysis = OptimizationAnalyzer().analyze(
            "Minimize f(x)=x^2 with initial guess 1, alpha 0.5, delta 0.1 using Univariate Search for 3 iterations"
        )
        self.assertIn("tolerance", analysis.missing)

    # // Function Name : test_ai_preserves_count
    # // Description   : Preserve a parseable source if AI omits/invents stopping controls.
    # // Author        : Aditya Bhaskar Sanap
    def test_ai_preserves_count(self):
        for proposed, missing in (
            (self.NORMALIZED, []),
            (self.NORMALIZED.replace("3 iterations", "5 iterations"), []),
            (self.NORMALIZED + " with tolerance 0.01", []),
            ("", ["tolerance"]),
        ):
            with self.subTest(proposed=proposed, missing=missing):
                payload = {
                    "question": proposed,
                    "methods": ["newton_raphson"],
                    "missing": missing,
                }
                assistant = QuestionAssistant(lambda _: json.dumps(payload))
                interpretation = assistant.interpret(self.QUESTION, 2)
                self.assertFalse(interpretation.missing)
                analysis = OptimizationAnalyzer().analyze(interpretation.question)
                self.assertEqual(analysis.parameters["max_iterations"], 3)
                self.assertIsNone(analysis.parameters["tolerance"])

    # // Function Name : test_streamlit_workflow
    # // Description   : Run the reported question through manual and mocked AI UI flows.
    # // Author        : Aditya Bhaskar Sanap
    def test_streamlit_workflow(self):
        from streamlit.testing.v1 import AppTest

        for use_ai in (False, True):
            with (
                self.subTest(use_ai=use_ai),
                patch.dict(os.environ, {"OM_LLM_API_KEY": "test", "OM_LLM_MODEL": "mock"}),
                patch.object(
                    QuestionAssistant,
                    "_request",
                    return_value=json.dumps(
                        {"question": "", "methods": [], "missing": ["tolerance"]}
                    ),
                ),
            ):
                app = AppTest.from_file(
                    str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60
                ).run()
                app.sidebar.radio(key="nav_unit").set_value(UnitNavigation.UNITS[1]).run()
                app.text_area(key="question").set_value(self.QUESTION).run()
                if use_ai:
                    app.button(key="u2_ai_understand").click().run()
                    next(
                        w for w in app.checkbox if w.label.startswith("I have checked")
                    ).check().run()
                app.button(key="u2_analyze").click().run()
                methods = next(w for w in app.selectbox if w.label == "Method to solve")
                self.assertEqual(methods.options, ["Newton–Raphson"])
                self.assertFalse(app.button(key="u2_solve").disabled)
                app.button(key="u2_solve").click().run()
                self.assertFalse(app.exception)
                run = app.session_state["completed"][2][0]
                self.assertEqual(len(run.result.iterations), 3)
                self.assertAlmostEqual(run.result.solution[0], 0.9998475609756098)
