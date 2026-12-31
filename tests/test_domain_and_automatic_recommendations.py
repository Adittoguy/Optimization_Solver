"""Regression coverage for copied equations, safe scalar domains and automatic ranking."""

import json
from pathlib import Path
import unittest
from unittest.mock import patch

from optimization_solver.analyzer import OptimizationAnalyzer, QuestionParameters
from optimization_solver.constrained import ConstrainedProblem
from optimization_solver.engine import OptimizationEngine
from optimization_solver.expression_parser import ExpressionParser
from optimization_solver.interactive_visualization import InteractiveVisualizer
from optimization_solver.learning.gradient_solver import GradientSolver
from optimization_solver.learning.navigation import UnitNavigation
from optimization_solver.lp_integration import LPIntegration
from optimization_solver.question_assistant import QuestionAssistant
from optimization_solver.recommendation import RecommendationEngine

ROOT = Path(__file__).resolve().parents[1]


class DomainAndAutomaticRecommendationsTests(unittest.TestCase):
    SOURCE = (
        r"Minimize the function \(f(x)=x^2+\frac{128}{x}\) for x>0, "
        "using the Secant method with initial guesses x_0=3 and x_1=5, "
        "and tolerance 0.001."
    )
    GRADIENT = (
        r"Minimize \(f(x_1,x_2)=\frac{6}{2}x_1^2+x_2^2\)"
        " starting from (4,4), with a tolerance of 0.01."
    )
    LINEAR = (
        r"Maximize \(\frac{6}{2}x_1+2x_2\)"
        + "\nSubject to\n"
        + r"\(x_1+x_2\leq4\)"
        + "\n"
        + r"\(x_1\leq2\)"
        + "\n"
        + r"\(x_1,x_2\geq0\)"
    )

    # // Function Name : test_reported_question
    # // Description   : Solve the exact copied question without an explicit recommendation request.
    # // Author        : Aditya Bhaskar Sanap
    def test_reported_question(self):
        rows = RecommendationEngine().ranked(self.SOURCE)
        self.assertEqual(rows[0].method, "secant")
        self.assertLessEqual(len(rows), 3)
        run = OptimizationEngine().solve(self.SOURCE)
        self.assertEqual(run.analysis.domain, ((">", 0.0),))
        self.assertEqual(run.analysis.parameters["lower"], 3)
        self.assertEqual(run.analysis.parameters["upper"], 5)
        self.assertEqual(len(run.result.iterations), 7)
        self.assertTrue(run.result.converged)
        self.assertAlmostEqual(run.result.solution[0], 4.000097519543351)
        self.assertAlmostEqual(run.result.objective_value, 48, places=6)
        for row in run.result.iterations:
            for key in ("x", "lower", "upper"):
                self.assertTrue(3 <= row[key] <= 5)
        xs = InteractiveVisualizer(run).primary_figure(1).data[0].x
        self.assertEqual((min(xs), max(xs)), (3, 5))

    # // Function Name : test_domain_validation
    # // Description   : Enforce strict, inclusive and chained bounds; reject unknown restrictions.
    # // Author        : Aditya Bhaskar Sanap
    def test_domain_validation(self):
        for domain in ("0<x<6", "x>=3 and x<=5", r"x\geq3 and x\leq5"):
            with self.subTest(domain=domain):
                self.assertTrue(
                    OptimizationAnalyzer().analyze(self.SOURCE.replace("x>0", domain)).ready
                )
        for domain in (
            "x>3",
            "x<5",
            "x>0 and x=4",
            "x>0 and y>0",
            "x>0 or x<0",
            "x^2>0",
            "x>0 and x<2",
            "x>0, x=4",
        ):
            with self.subTest(domain=domain), self.assertRaises(ValueError):
                OptimizationEngine().solve(self.SOURCE.replace("x>0", domain))
        with self.assertRaises(ValueError):
            OptimizationEngine().solve(self.SOURCE, method_override="newton_raphson")
        with self.assertRaises(ValueError):
            OptimizationEngine().solve(self.SOURCE.replace("x_0=3", "x_0=-1"))
        with self.assertRaises(ValueError):
            OptimizationEngine().solve(self.SOURCE + " over [2,6]")
        missing_interval = "Minimize f(x)=x^2+128/x for x>0 with tolerance 0.001"
        self.assertIn(
            "finite search interval",
            OptimizationAnalyzer().analyze(missing_interval).missing[0],
        )
        for unsupported in ("x ∈ (0,10)", r"x \in (0,10)", "x is an integer"):
            with self.subTest(unsupported=unsupported), self.assertRaises(ValueError):
                OptimizationEngine().solve(self.SOURCE.replace("x>0", unsupported))
        self.assertTrue(
            OptimizationAnalyzer().analyze(self.SOURCE.replace(" for x>0", ", x>0")).ready
        )
        # A trailing equality is not silently ignored.
        with self.assertRaises(ValueError):
            OptimizationEngine().solve(self.SOURCE + " where x=4")

    # // Function Name : test_model_cannot_discard_domain
    # // Description   : Ignore an erroneous cross-unit interpretation or omitted domain.
    # // Author        : Aditya Bhaskar Sanap
    def test_model_cannot_discard_domain(self):
        def transport(messages):
            self.assertIn("even when the user only states", messages[0]["content"])
            return json.dumps(
                {
                    "unit": 4,
                    "question": "Minimize x^2+128/x over [3,5] with tolerance 0.001",
                    "methods": ["Graphical optimization"],
                    "missing": ["constraints"],
                }
            )

        data = QuestionAssistant(transport).interpret(self.SOURCE)
        self.assertEqual(data.unit, 2)
        self.assertEqual(data.question, self.SOURCE)
        self.assertFalse(data.missing)
        self.assertEqual(QuestionAssistant.suggest_unit(self.SOURCE, 3), 2)
        bad = self.SOURCE.replace("x>0", "x>3")
        bad_data = QuestionAssistant(
            lambda _: json.dumps(
                {
                    "question": "Minimize x^2+128/x over [3,5] with tolerance 0.001",
                    "methods": ["secant"],
                    "missing": [],
                }
            )
        ).interpret(bad, 2)
        self.assertFalse(bad_data.question)
        self.assertIn("inside the stated domain", bad_data.missing[0])
        misrouted = QuestionAssistant(transport).interpret(bad)
        self.assertEqual(misrouted.unit, 2)
        self.assertFalse(misrouted.question)
        self.assertIn("inside the stated domain", misrouted.missing[0])

    # // Function Name : test_automatic_method_ranking
    # // Description   : Rank eligible methods with no recommendation instruction and respect explicit intent.
    # // Author        : Aditya Bhaskar Sanap
    def test_automatic_method_ranking(self):
        no_explicit = self.SOURCE.replace("using the Secant method ", "")
        self.assertEqual(RecommendationEngine().ranked(no_explicit)[0].method, "bisection")
        self.assertEqual(OptimizationEngine().solve(no_explicit).result.solution, (4.0,))
        # When neither midpoint nor first secant candidate is exact, a pair of
        # explicitly supplied guesses provides evidence in favor of Secant.
        no_midpoint = no_explicit.replace("x_1=5", "x_1=6")
        self.assertEqual(RecommendationEngine().ranked(no_midpoint)[0].method, "secant")
        g = GradientSolver()
        req = g.parse(self.GRADIENT)
        _, rows = g.analyze(req)
        self.assertTrue(rows)
        self.assertTrue(any(row["Method"] == "Conjugate Gradient Method" for row in rows))
        p = ConstrainedProblem.from_question(self.LINEAR)
        model = LPIntegration.from_question(self.LINEAR)
        self.assertEqual(list(model.c), [3.0, 2.0])
        for unit, problem in ((4, p), (5, model)):
            rows = LPIntegration.recommendations(problem, unit=unit)
            self.assertTrue(any(row["Applicability"] == "Recommended" for row in rows))

    # // Function Name : test_fraction_normalizer
    # // Description   : Preserve nested arithmetic and reject unsupported or malformed LaTeX.
    # // Author        : Aditya Bhaskar Sanap
    def test_fraction_normalizer(self):
        parser = ExpressionParser()
        source = QuestionParameters.normalize_expression(
            r"\frac{1}{\frac{2}{x}}+\dfrac{x^{2}}{2}"
        )
        self.assertAlmostEqual(parser.evaluate(parser.parse(source), {"x": 4}), 10)
        for malformed in (r"\frac{128}{x", r"\frac{128}x", r"\sum_{i=0}^{3}x^i"):
            with self.subTest(malformed=malformed), self.assertRaises(ValueError):
                parser.parse(QuestionParameters.normalize_notation(malformed))

    # // Function Name : test_streamlit_without_recommendation_suffix
    # // Description   : Exercise real workspaces using plain mathematical questions.
    # // Author        : Aditya Bhaskar Sanap
    def test_streamlit_without_recommendation_suffix(self):
        from streamlit.testing.v1 import AppTest

        with patch.dict("os.environ", {"OM_LLM_API_KEY": "", "OM_LLM_MODEL": ""}):
            app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
            for unit in range(2, 6):
                app.sidebar.radio(key="nav_unit").set_value(
                    UnitNavigation.UNITS[unit - 1]
                ).run()
                app.radio(key=f"u{unit}_workspace").set_value("Numerical Solver").run()
                if unit == 2:
                    app.text_area(key="question").set_value(self.SOURCE).run()
                elif unit == 3:
                    app.text_area(key="u3_question").set_value(self.GRADIENT).run()
                else:
                    app.radio(key=f"u{unit}_mode").set_value("Natural language").run()
                    next(
                        x for x in app.text_area if x.label == "Optimization question"
                    ).set_value(self.LINEAR).run()
                if unit <= 3:
                    app.button(key=f"u{unit}_analyze").click().run()
                self.assertFalse(app.exception)
                self.assertTrue(
                    any(h.value == "Recommended methods" for h in app.subheader), unit
                )
                self.assertFalse(app.button(key=f"u{unit}_solve").disabled, unit)
                if unit == 2:
                    app.button(key="u2_solve").click().run()
                    self.assertFalse(app.exception)
                    self.assertEqual(
                        len(app.session_state["completed"][2][0].result.iterations), 7
                    )
