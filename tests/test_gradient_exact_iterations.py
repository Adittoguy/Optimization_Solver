"""Regression coverage for fixed-count gradient questions and AI rewrites."""

import json
from pathlib import Path
import unittest
from unittest.mock import patch

import sympy as sp

from optimization_solver.learning.gradient_solver import GradientSolver
from optimization_solver.learning.navigation import UnitNavigation
from optimization_solver.question_assistant import QuestionAssistant


class GradientExactIterationTests(unittest.TestCase):
    """Keep the original method, iteration count, and mathematical model."""

    SOURCE = (
        "Minimize f(x1,x2)=3*x1^2+x2^2 using the Steepest Descent method, "
        "starting from (4,4). Perform exactly two iterations."
    )
    PROPOSAL = "Minimize f(x1,x2)=3*x1^2+x2^2 starting from (4,4) with exactly two iterations."
    METHOD = "Steepest Descent Method"

    # // Function Name : test_reported_question
    # // Description   : Reproduce the original and proposed inputs and verify both updates.
    # // Author        : Aditya Bhaskar Sanap
    def test_reported_question(self):
        solver = GradientSolver()
        for question in (self.SOURCE, self.PROPOSAL):
            with self.subTest(question=question):
                request = solver.parse(question)
                self.assertEqual(request["point"], [4, 4])
                self.assertEqual(request["limit"], 2)
                self.assertIsNone(request["epsilon"])
                _, ranked = solver.analyze(request, self.SOURCE)
                self.assertEqual(
                    next(row["Method"] for row in ranked if row["Status"] == "Recommended"),
                    self.METHOD,
                )
                _, result, sign = solver.solve(request, self.METHOD)
                self.assertEqual(sign, 1)
                self.assertEqual(len(result["rows"]), 2)
                first, second = result["rows"]
                self.assertEqual(first["alpha"], sp.Rational(5, 28))
                self.assertEqual(tuple(first["updated"]), (sp.Rational(-2, 7), sp.Rational(18, 7)))
                self.assertEqual(second["alpha"], sp.Rational(5, 12))
                self.assertEqual(tuple(result["point"]), (sp.Rational(3, 7), sp.Rational(3, 7)))
                self.assertEqual(result["value"], sp.Rational(36, 49))
                self.assertFalse(result["converged"])
                self.assertIn("2 requested updates", result["message"])
        self.assertEqual(solver.parse(self.SOURCE)["method"], self.METHOD)

    # // Function Name : test_iteration_wording_and_validation
    # // Description   : Accept ordinary count syntax without silently dropping restrictions.
    # // Author        : Aditya Bhaskar Sanap
    def test_iteration_wording_and_validation(self):
        solver = GradientSolver()
        base = "Minimize f(x1,x2)=3*x1^2+x2^2 starting from (4,4)"
        for suffix, expected in (
            (" with exactly two iterations", 2),
            (" for exactly 2 iterations", 2),
            (".\nPerform exactly two iterations.", 2),
            ("; carry out two iterations", 2),
            (" with iteration limit of 2", 2),
            (" with maximum iterations: 2", 2),
            (" for twenty-one iterations", 21),
            (" for 100 iterations", 100),
        ):
            with self.subTest(suffix=suffix):
                model = solver.parse(base + suffix)
                self.assertEqual(model["limit"], expected)
                self.assertIsNone(model["epsilon"])
        model = solver.parse(base + " with tolerance 0.01 and maximum iterations 2")
        self.assertEqual(model["epsilon"], 0.01)
        self.assertEqual(model["limit"], 2)
        for suffix in (
            " for 0 iterations",
            " for -2 iterations",
            " for 2.5 iterations",
            " for 101 iterations",
            " for exactly two iterations, and 2 iterations",
            " for 2 iterations. Perform 3 iterations",
            " for two iterations subject to x1>=0",
            " for two iterations with a different initial point (1,1)",
        ):
            with self.subTest(suffix=suffix), self.assertRaises(ValueError):
                solver.parse(base + suffix)

    # // Function Name : test_source_priority
    # // Description   : Keep the complete original when AI removes the method or changes controls.
    # // Author        : Aditya Bhaskar Sanap
    def test_source_priority(self):
        for proposal in (
            self.PROPOSAL,
            self.PROPOSAL.replace("two", "three"),
            self.PROPOSAL.replace("exactly two iterations", "tolerance 0.01"),
        ):
            with self.subTest(proposal=proposal):
                response = {
                    "question": proposal,
                    "methods": ["Conjugate Gradient Method"],
                    "missing": [],
                }
                result = QuestionAssistant(lambda _: json.dumps(response)).interpret(self.SOURCE, 3)
                self.assertEqual(result.question, self.SOURCE)
                self.assertFalse(result.missing)
                model = GradientSolver().parse(result.question)
                self.assertEqual(model["method"], self.METHOD)
                self.assertEqual(model["limit"], 2)
                self.assertIsNone(model["epsilon"])

    # // Function Name : test_narrative_controls
    # // Description   : Reject changed or invented controls in otherwise necessary AI rewrites.
    # // Author        : Aditya Bhaskar Sanap
    def test_narrative_controls(self):
        source = "Find the minimum of the given quadratic model. Perform exactly two iterations."
        for proposal, allowed in (
            (self.PROPOSAL, True),
            (self.PROPOSAL.replace("two", "three"), False),
            (self.PROPOSAL.replace("exactly two iterations", "tolerance 0.01"), False),
            (self.PROPOSAL.rstrip(".") + " and tolerance 0.01", False),
        ):
            with self.subTest(proposal=proposal):
                response = {"question": proposal, "methods": [], "missing": []}
                result = QuestionAssistant(lambda _: json.dumps(response)).interpret(source, 3)
                self.assertEqual(bool(result.question), allowed)
                self.assertEqual(bool(result.missing), not allowed)

    # // Function Name : test_streamlit_exact_count
    # // Description   : Exercise the actual student workflow with and without the AI rewrite.
    # // Author        : Aditya Bhaskar Sanap
    def test_streamlit_exact_count(self):
        from streamlit.testing.v1 import AppTest

        response = json.dumps(
            {
                "question": self.PROPOSAL,
                "methods": ["Conjugate Gradient Method"],
                "missing": [],
            }
        )
        for enabled in (False, True):
            with (
                self.subTest(ai=enabled),
                patch.dict(
                    "os.environ",
                    {
                        "OM_LLM_API_KEY": "dummy" if enabled else "",
                        "OM_LLM_MODEL": "mock" if enabled else "",
                    },
                ),
                patch.object(QuestionAssistant, "_request", return_value=response),
            ):
                app = AppTest.from_file(
                    str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60
                ).run()
                app.sidebar.radio(key="nav_unit").set_value(UnitNavigation.UNITS[2]).run()
                app.text_area(key="u3_question").set_value(self.SOURCE).run()
                if enabled:
                    app.button(key="u3_ai_understand").click().run()
                    self.assertFalse(app.exception)
                    next(
                        w for w in app.checkbox if w.label.startswith("I have checked")
                    ).check().run()
                app.button(key="u3_analyze").click().run()
                self.assertFalse(app.exception)
                self.assertFalse(app.error)
                self.assertEqual(app.selectbox(key="u3_method").value, self.METHOD)
                self.assertFalse(app.button(key="u3_solve").disabled)
                app.button(key="u3_solve").click().run()
                self.assertFalse(app.exception)
                result = app.session_state["u3_completed"][2][0][2]
                self.assertEqual(len(result["rows"]), 2)
                self.assertEqual(tuple(result["point"]), (sp.Rational(3, 7), sp.Rational(3, 7)))
                self.assertEqual(result["value"], sp.Rational(36, 49))
                self.assertFalse(result["converged"])
