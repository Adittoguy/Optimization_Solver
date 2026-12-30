"""Regression coverage for question wording, controls, routing and mathematical fidelity."""

import json
from pathlib import Path
import unittest
from unittest.mock import patch

from optimization_solver.analyzer import OptimizationAnalyzer, QuestionParameters
from optimization_solver.engine import OptimizationEngine
from optimization_solver.expression_parser import ExpressionParser
from optimization_solver.learning.gradient_solver import GradientSolver
from optimization_solver.learning.navigation import UnitNavigation
from optimization_solver.constrained import ConstrainedProblem, GraphicalSolver
from optimization_solver.lp_integration import LPIntegration
from optimization_solver.linear_programming import SimplexSolver
from optimization_solver.question_assistant import QuestionAssistant
from optimization_solver.recommendation import RecommendationEngine


class QuestionRecoveryTests(unittest.TestCase):
    """Reproduce the user acceptance failures and verify all numerical chapter paths."""

    NOISY = "Minimize f(v,d)=(v-4)^2+3(d-2)^2+vd+10 " "starting from (2,1) without derivatives"

    # // Function Name : test_reported_direct_search_questions
    # // Description   : Reproduce exact natural-language direct search questions.
    # // Author        : Aditya Bhaskar Sanap
    def test_reported_direct_search_questions(self):
        for method, key in (
            ("univariate search", "univariate_search"),
            ("Hooke-Jeeves pattern search", "hooke_jeeves"),
        ):
            with self.subTest(method=method):
                q = (
                    "Minimize f(x1,x2) = (x1-2)^2 + (x2-3)^2 starting from (0,0) "
                    f"using {method} with initial step size 0.5, step reduction 0.1 and tolerance 0.01."
                )
                analysis = OptimizationAnalyzer().analyze(q)
                self.assertTrue(analysis.ready, analysis.missing)
                self.assertEqual(analysis.method, key)
                self.assertEqual(
                    analysis.parameters,
                    {"initial": (0.0, 0.0), "alpha": 0.5, "delta": 0.1, "tolerance": 0.01},
                )
                self.assertEqual(RecommendationEngine().ranked(q)[0].method, key)
                result = OptimizationEngine().solve(q).result
                self.assertEqual(result.solution, (2.0, 3.0))
                self.assertEqual(result.objective_value, 0.0)
                self.assertTrue(result.converged)
                self.assertLessEqual(result.iterations[-1]["alpha"], 0.01)

    # // Function Name : test_missing_controls_and_named_variable_order
    # // Description   : Keep the original problem and allow explicit completion.
    # // Author        : Aditya Bhaskar Sanap
    def test_missing_controls_and_named_variable_order(self):
        result = OptimizationAnalyzer().analyze(self.NOISY)
        self.assertEqual(result.variables, ("d", "v"))
        self.assertEqual(result.parameters["initial"], (1.0, 2.0))
        self.assertEqual(result.expression, "(v-4)**2+3*(d-2)**2+v*d+10")
        self.assertFalse(result.ready)
        self.assertFalse(RecommendationEngine().ranked(self.NOISY))
        pending = RecommendationEngine().pending(self.NOISY)
        self.assertEqual([r.method for r in pending], ["hooke_jeeves", "univariate_search"])
        for method in pending:
            self.assertEqual(set(method.missing), {"alpha", "delta", "tolerance"})
            run = OptimizationEngine().solve(
                self.NOISY + " with alpha=0.5 delta=0.1 tolerance=0.01",
                method_override=method.method,
            )
            self.assertTrue(run.result.converged)
            self.assertAlmostEqual(run.result.solution[0], 16 / 11, delta=0.02)
            self.assertAlmostEqual(run.result.solution[1], 36 / 11, delta=0.02)
            self.assertAlmostEqual(run.result.objective_value, 178 / 11, delta=0.001)

    # // Function Name : test_controls_and_small_values
    # // Description   : Distinguish bracketing increments and preserve genuine tiny values.
    # // Author        : Aditya Bhaskar Sanap
    def test_controls_and_small_values(self):
        p = QuestionParameters.extract("over [0,5] with initial step size 0.2")
        self.assertEqual(p["delta"], 0.2)
        self.assertNotIn("alpha", p)
        with self.assertRaises(ValueError):
            QuestionParameters.extract("alpha=.5 initial step size .3 starting from (0,0)")
        parser = ExpressionParser()
        self.assertEqual(parser.evaluate(parser.parse("(x-2)^2"), {"x": 2.0}), 0.0)
        self.assertGreater(parser.evaluate(parser.parse("1e-100*x/10"), {"x": 1.0}), 0.0)

    # // Function Name : test_ai_preserves_partial_source_and_routes
    # // Description   : Reject AI inventions and inappropriate gradient selection.
    # // Author        : Aditya Bhaskar Sanap
    def test_ai_preserves_partial_source_and_routes(self):
        payload = {
            "question": "Minimize x1^2+x2^2 with initial point (2,1)",
            "methods": ["Steepest Descent Method"],
            "missing": [],
        }
        interpretation = QuestionAssistant(lambda _: json.dumps(payload)).interpret(
            self.NOISY, 3
        )
        self.assertEqual(interpretation.unit, 2)
        self.assertEqual(interpretation.question, self.NOISY)
        self.assertEqual(interpretation.methods, ())
        self.assertEqual(QuestionAssistant.suggest_unit(self.NOISY, 3), 2)
        self.assertEqual(
            QuestionAssistant.suggest_unit("Minimize x1^2+x2^2 using steepest descent", 2), 3
        )
        self.assertEqual(
            QuestionAssistant.suggest_unit(
                "Maximize x1+x2 subject to x1+x2<=4 using simplex", 2
            ),
            5,
        )
        self.assertEqual(
            QuestionAssistant.suggest_unit(
                "Maximize x1+x2 subject to x1+x2<=4 using graphical method", 2
            ),
            4,
        )

    # // Function Name : test_gradient_and_constrained_variants
    # // Description   : Verify gradient and constrained chapters accept mathematical notation.
    # // Author        : Aditya Bhaskar Sanap
    def test_gradient_and_constrained_variants(self):
        solver = GradientSolver()
        req = solver.parse(
            "Minimize f(v,d)=(v-4)^2+3(d-2)^2+vd+10 starting from (2,1) for three iterations"
        )
        self.assertEqual(tuple(map(str, req["problem"].variables)), ("v", "d"))
        self.assertEqual(req["limit"], 3)
        _, result, _ = solver.solve(req, "Conjugate Gradient Method")
        self.assertAlmostEqual(float(result["point"][0]), 36 / 11)
        self.assertAlmostEqual(float(result["point"][1]), 16 / 11)
        q = "Maximize 3x₁+2x₂\nSubject to\nx₁+x₂ <= 4\nx₁ <= 2\nx₁,x₂ >= 0"
        model = LPIntegration.from_question(q)
        graph = ConstrainedProblem.from_question(q)
        self.assertTrue(graph.feasible((2, 2)))
        graphical = GraphicalSolver().solve(graph)
        simplex = SimplexSolver().solve(model)
        self.assertAlmostEqual(graphical.value, 10.0)
        self.assertAlmostEqual(simplex["objective"], 10.0)
        self.assertEqual(tuple(model.c), (3.0, 2.0))
        self.assertIsNone(QuestionAssistant.suggest_unit(q, 4))
        self.assertIsNone(QuestionAssistant.suggest_unit(q, 5))

    # // Function Name : test_streamlit_recovery
    # // Description   : Route a question from Unit 3 to Unit 2, fill controls, and solve.
    # // Author        : Aditya Bhaskar Sanap
    def test_streamlit_recovery(self):
        from streamlit.testing.v1 import AppTest

        with patch.dict("os.environ", {"OM_LLM_API_KEY": "", "OM_LLM_MODEL": ""}):
            app = AppTest.from_file(
                str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60
            ).run()
            self.assertEqual(app.sidebar.radio(key="nav_unit").value, UnitNavigation.UNITS[0])
            app.sidebar.radio(key="nav_unit").set_value(UnitNavigation.UNITS[2]).run()
            app.text_area(key="u3_question").set_value(self.NOISY).run()
            app.button(key="u3_ai_route").click().run()
            self.assertFalse(app.exception)
            self.assertEqual(app.sidebar.radio(key="nav_unit").value, UnitNavigation.UNITS[1])
            self.assertEqual(app.text_area(key="question").value, self.NOISY)
            app.button(key="u2_analyze").click().run()
            self.assertFalse(app.exception)
            self.assertTrue(app.button(key="u2_solve").disabled)
            values = {
                "Initial step size (alpha)": 0.5,
                "Step reduction / increment (delta)": 0.1,
                "Tolerance (epsilon)": 0.01,
            }
            for field in app.number_input:
                if field.label in values:
                    field.set_value(values[field.label])
            next(
                button for button in app.button if button.label == "Apply values and analyze"
            ).click().run()
            self.assertFalse(app.exception)
            self.assertFalse(app.button(key="u2_solve").disabled)
            app.button(key="u2_solve").click().run()
            self.assertFalse(app.exception)
            run = app.session_state["completed"][2][0]
            self.assertAlmostEqual(run.result.objective_value, 178 / 11, delta=0.001)
