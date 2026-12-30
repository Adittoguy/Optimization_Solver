"""Regression tests for copied math and tolerance-only gradient questions."""

import json
from pathlib import Path
import unittest
from unittest.mock import patch

from optimization_solver.analyzer import OptimizationAnalyzer
from optimization_solver.constrained import ConstrainedProblem, GraphicalSolver
from optimization_solver.engine import OptimizationEngine
from optimization_solver.learning.gradient_solver import GradientSolver
from optimization_solver.learning.navigation import UnitNavigation
from optimization_solver.linear_programming import SimplexSolver
from optimization_solver.lp_integration import LPIntegration
from optimization_solver.question_assistant import QuestionAssistant


class CopiedMathQuestionTests(unittest.TestCase):
    """Validate the actual pasted question and equivalent notation across units."""

    QUESTION = (
        r"Minimize \(f(x_1,x_2)=3x_1^2+x_2^2\), starting from (4,4), "
        "with a tolerance of 0.01. Recommend the most suitable optimization method."
    )

    # // Function Name : test_reported_tolerance_only_question
    # // Description   : Verify copied question, recommendation, and exact two-gradient updates.
    # // Author        : Aditya Bhaskar Sanap
    def test_reported_tolerance_only_question(self):
        solver = GradientSolver()
        model = solver.parse(self.QUESTION)
        self.assertEqual(model["epsilon"], 0.01)
        self.assertEqual(model["limit"], 40)
        self.assertTrue(model["default_limit"])
        self.assertFalse(model["default_accuracy"])
        _, rows = solver.analyze(model)
        self.assertEqual(
            next(row["Method"] for row in rows if row["Status"] == "Recommended"),
            "Conjugate Gradient Method",
        )
        _, result, _ = solver.solve(model, "Conjugate Gradient Method")
        self.assertTrue(result["converged"])
        self.assertEqual(tuple(result["point"]), (0, 0))
        self.assertEqual(result["value"], 0)
        self.assertEqual(len(result["rows"]), 2)

    # // Function Name : test_ai_cannot_require_optional_count
    # // Description   : Ignore a model's false missing-iteration flag for a complete question.
    # // Author        : Aditya Bhaskar Sanap
    def test_ai_cannot_require_optional_count(self):
        reply = {"question": "", "methods": [], "missing": ["iteration limit N"]}
        result = QuestionAssistant(lambda _: json.dumps(reply)).interpret(self.QUESTION, 3)
        self.assertEqual(result.question, self.QUESTION)
        self.assertFalse(result.missing)
        result = QuestionAssistant(lambda _: json.dumps({**reply, "unit": None})).interpret(
            self.QUESTION
        )
        self.assertEqual(result.unit, 3)
        self.assertFalse(result.missing)
        # An unfamiliar narrative still requires review, but not a redundant numerical control.
        source = "A manufacturing model is to be minimized, using tolerance 0.01."
        proposal = "Minimize f(x)=3*x1^2+x2^2 with initial point (4,4) and tolerance 0.01"
        result = QuestionAssistant(
            lambda _: json.dumps({**reply, "question": proposal})
        ).interpret(source, 3)
        self.assertEqual(result.question, proposal)
        self.assertFalse(result.missing)
        wrong = QuestionAssistant(
            lambda _: json.dumps({**reply, "question": proposal.replace("0.01", "0.1")})
        ).interpret(source, 3)
        self.assertTrue(wrong.missing)

    # // Function Name : test_notation_variants_and_invalid_controls
    # // Description   : Preserve fixed counts and reject unsupported or conflicting restrictions.
    # // Author        : Aditya Bhaskar Sanap
    def test_notation_variants_and_invalid_controls(self):
        solver = GradientSolver()
        model = solver.parse(
            r"Minimize \(f(x_{1},x_{2})=3x_{1}^{2}+x_{2}^{2}\) starting from (4,4) for two iterations"
        )
        self.assertIsNone(model["epsilon"])
        self.assertEqual(model["limit"], 2)
        self.assertFalse(model["default_limit"])
        for q in (
            self.QUESTION.replace("0.01", "-0.01"),
            self.QUESTION.replace("0.01", "0.01 and tolerance 0.02"),
            self.QUESTION.replace("0.01", r"0.01 subject to \(x_1\geq1\)"),
        ):
            with self.subTest(q=q), self.assertRaises(ValueError):
                solver.parse(q)

    # // Function Name : test_other_units_copied_notation
    # // Description   : Verify copied equations in Units 2, 4 and 5 preserve the math.
    # // Author        : Aditya Bhaskar Sanap
    def test_other_units_copied_notation(self):
        q = r"Minimize \(f(x)=(x-3)^{2}\), over \([0,6]\), with a tolerance of 0.01 using bisection"
        result = OptimizationEngine().solve(q)
        self.assertEqual(result.analysis.method, "bisection")
        self.assertAlmostEqual(result.result.solution[0], 3.0)
        q = (
            "Maximize "
            + r"\(3x_1+2x_2\)"
            + "\nSubject to\n"
            + "\n".join((r"\(x_1+x_2\leq4\)", r"\(x_1\leq2\)", r"\(x_1,x_2\geq0\)"))
            + "\nRecommend the most suitable optimization method."
        )
        graphical = GraphicalSolver().solve(ConstrainedProblem.from_question(q))
        simplex = SimplexSolver().solve(LPIntegration.from_question(q))
        self.assertAlmostEqual(graphical.value, 10.0)
        self.assertAlmostEqual(simplex["objective"], 10.0)

    # // Function Name : test_streamlit_reported_question_with_ai
    # // Description   : Reproduce the screenshot with an intentionally incorrect provider response.
    # // Author        : Aditya Bhaskar Sanap
    def test_streamlit_reported_question_with_ai(self):
        from streamlit.testing.v1 import AppTest

        response = json.dumps({"question": "", "methods": [], "missing": ["iteration limit N"]})
        with (
            patch.dict("os.environ", {"OM_LLM_API_KEY": "dummy", "OM_LLM_MODEL": "mock"}),
            patch.object(QuestionAssistant, "_request", return_value=response),
        ):
            app = AppTest.from_file(
                str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60
            ).run()
            app.sidebar.radio(key="nav_unit").set_value(UnitNavigation.UNITS[2]).run()
            app.text_area(key="u3_question").set_value(self.QUESTION).run()
            app.button(key="u3_ai_understand").click().run()
            self.assertFalse(app.exception)
            self.assertFalse(any("iteration limit N" in w.value for w in app.warning))
            next(w for w in app.checkbox if w.label.startswith("I have checked")).check().run()
            app.button(key="u3_analyze").click().run()
            self.assertFalse(app.exception)
            self.assertEqual(
                app.selectbox(key="u3_method").options[0], "Conjugate Gradient Method"
            )
            app.selectbox(key="u3_method").set_value("Conjugate Gradient Method").run()
            app.button(key="u3_solve").click().run()
            self.assertFalse(app.exception)
            run = app.session_state["u3_completed"][2][0][2]
            self.assertEqual(tuple(run["point"]), (0, 0))
            self.assertEqual(len(run["rows"]), 2)
