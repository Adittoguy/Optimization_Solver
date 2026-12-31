"""Preserve named engineering objectives and refuse invalid textbook Secant brackets."""

import json
from pathlib import Path
import unittest
from unittest.mock import patch

from optimization_solver.analyzer import OptimizationAnalyzer
from optimization_solver.engine import OptimizationEngine
from optimization_solver.learning.navigation import UnitNavigation
from optimization_solver.question_assistant import QuestionAssistant
from optimization_solver.recommendation import RecommendationEngine

ROOT = Path(__file__).resolve().parents[1]


class EngineeringSecantTests(unittest.TestCase):
    QUESTION = (
        "An engineer wants to minimize the daily operating cost C(q) (in ₹ thousands) "
        "of a water pump by optimizing its flow rate q (in m³/min), modeled as:\n"
        r"\(C(q)=q^{3}-9q^{2}+15q+50\quad \text{for} q>0\)"
        "\nUsing the Secant Method for Optimization (C'(q) = 0) with initial trial points "
        "q₀ = 4.0 and q₁ = 4.5:\n"
        r"1. Perform three iterations to find the optimal flow rate \(q^{*}\)."
        "\n"
        r"2. Compute the minimum daily operating cost \(C(q^*)\) and verify it is a minimum."
    )
    CORRECTED = QUESTION.replace("q₁ = 4.5", "q₁ = 6")
    PROPOSAL = json.dumps(
        {
            "question": "Minimize C(q)=q^3-9*q^2+15*q+50 for q>0 over [4,6] using Secant for 3 iterations",
            "methods": ["secant"],
            "missing": [],
        }
    )

    # // Function Name : test_invalid_engineering_bracket
    # // Description   : Preserve the source and block the invalid named trial pair.
    # // Author        : Aditya Bhaskar Sanap
    def test_invalid_engineering_bracket(self):
        request = OptimizationAnalyzer().analyze(self.QUESTION)
        self.assertEqual(request.variables, ("q",))
        self.assertEqual(request.domain, ((">", 0.0),))
        self.assertFalse(request.constraints)
        self.assertFalse(request.ready)
        self.assertEqual(request.parameters["max_iterations"], 3)
        self.assertIn("Derivative at 4 = -9; at 4.5 = -5.25", request.trial_bracket_error)
        with self.assertRaisesRegex(ValueError, "starting guesses do not bracket"):
            RecommendationEngine().ranked(self.QUESTION)
        for method in ("secant", "golden_section"):
            with self.assertRaisesRegex(ValueError, "starting guesses do not bracket"):
                OptimizationEngine().solve(self.QUESTION, method_override=method)

    # // Function Name : test_corrected_bracket
    # // Description   : Run three unchanged textbook Secant updates with a valid bracket.
    # // Author        : Aditya Bhaskar Sanap
    def test_corrected_bracket(self):
        run = OptimizationEngine().solve(self.CORRECTED)
        self.assertEqual(run.analysis.method, "secant")
        self.assertIsNone(run.analysis.parameters["tolerance"])
        self.assertEqual(len(run.result.iterations), 3)
        for row, expected in zip(
            run.result.iterations, (4.75, 4.947368421052632, 4.98936170212766)
        ):
            self.assertAlmostEqual(row["x"], expected)
        self.assertAlmostEqual(run.result.objective_value, 25.00067783631758)
        self.assertFalse(run.result.converged)
        self.assertEqual(RecommendationEngine().ranked(self.CORRECTED)[0].method, "secant")

    # // Function Name : test_ai_cannot_change_guesses
    # // Description   : Reject a provider's invented valid bracket even though the source has no valid one.
    # // Author        : Aditya Bhaskar Sanap
    def test_ai_cannot_change_guesses(self):
        answer = QuestionAssistant(lambda _: self.PROPOSAL).interpret(self.QUESTION, 2)
        self.assertEqual(answer.question, self.QUESTION)
        self.assertIn("Derivative at 4 = -9; at 4.5 = -5.25", answer.missing[0])

    # // Function Name : test_streamlit_engineering_question
    # // Description   : Show the actionable diagnostic and solve only the corrected input.
    # // Author        : Aditya Bhaskar Sanap
    def test_streamlit_engineering_question(self):
        from streamlit.testing.v1 import AppTest

        with (
            patch.dict("os.environ", {"OM_LLM_API_KEY": "dummy", "OM_LLM_MODEL": "mock"}),
            patch.object(QuestionAssistant, "_request", return_value=self.PROPOSAL),
        ):
            app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
            app.sidebar.radio(key="nav_unit").set_value(UnitNavigation.UNITS[1]).run()
            app.radio(key="u2_workspace").set_value("Numerical Solver").run()
            app.text_area(key="question").set_value(self.QUESTION).run()
            app.button(key="u2_ai_understand").click().run()
            self.assertFalse(app.exception)
            self.assertTrue(any("Derivative at 4 = -9" in w.value for w in app.warning))
            app.button(key="u2_analyze").click().run()
            self.assertTrue(app.button(key="u2_solve").disabled)
            self.assertTrue(
                any("starting guesses do not bracket" in w.value for w in app.warning)
            )
            app.text_area(key="question").set_value(self.CORRECTED).run()
            app.button(key="u2_analyze").click().run()
            self.assertFalse(app.button(key="u2_solve").disabled)
            app.button(key="u2_solve").click().run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.session_state["completed"][2][0].result.iterations), 3)
