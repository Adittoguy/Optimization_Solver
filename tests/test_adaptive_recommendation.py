"""Final recommendation acceptance matrix across the five course units."""

import json
import os
from pathlib import Path
import unittest
from unittest.mock import MagicMock, patch

import numpy as np

from app import EXAMPLES
from optimization_solver.analyzer import OptimizationAnalyzer, QuestionParameters
from optimization_solver.comparison import MethodComparison
from optimization_solver.constrained import ConstrainedProblem, GraphicalSolver
from optimization_solver.engine import OptimizationEngine, REGISTRY
from optimization_solver.learning.gradient_solver import GradientSolver
from optimization_solver.linear_programming import LinearProgram, SimplexSolver
from optimization_solver.lp_integration import LPIntegration
from optimization_solver.method_intent import MethodIntent
from optimization_solver.methods.newton_raphson import NewtonRaphson
from optimization_solver.question_assistant import QuestionAssistant
from optimization_solver.recommendation import RecommendationEngine
from optimization_solver.stopping import StoppingCriteria
from optimization_solver.worked_steps import WorkedSteps
from optimization_solver.workspace_ui import WorkspaceUI


class AdaptiveRecommendationTests(unittest.TestCase):
    """Test mathematical eligibility, ranking, solver results and interpretation."""

    CUBIC = (
        "Maximize the single-variable unimodal function f(x)=-x^3+3x^2+9x-5 "
        "on the initial interval [a_0, b_0] = [0, 5] tolerance 0.01 "
        "recommend the optimization methods"
    )
    LP = "Maximize 4*x1+x2\nSubject to\n2*x1+x2<=20\n7*x1+x2<=49\nx1,x2>=0"

    # // Function Name : methods
    # // Description   : Collect ranked method identifiers.
    # // Author        : Aditya Bhaskar Sanap
    @staticmethod
    def methods(question, **kwargs):
        return tuple(r.method for r in RecommendationEngine().ranked(question, **kwargs))

    # // Function Name : test_reported_golden_section
    # // Description   : Reproduce the reported comparison and verify both stopping tests.
    # // Author        : Aditya Bhaskar Sanap
    def test_reported_golden_section(self):
        self.assertEqual(
            self.methods(self.CUBIC), ("golden_section", "bisection", "interval_halving")
        )
        runs = MethodComparison().compare(self.CUBIC, self.methods(self.CUBIC))
        g, b, _ = [item.result.result for item in runs]
        self.assertEqual((len(g.iterations), len(b.iterations)), (10, 11))
        self.assertAlmostEqual(g.solution[0], 3.004065, places=5)
        self.assertAlmostEqual(b.solution[0], 3.00048828125)
        self.assertAlmostEqual(g.objective_value, 22, delta=0.0002)
        self.assertAlmostEqual(b.objective_value, 22, delta=0.00001)
        self.assertLessEqual((g.bracket[1] - g.bracket[0]) / 5, 0.01)
        self.assertLessEqual(abs(-3 * b.solution[0] ** 2 + 6 * b.solution[0] + 9), 0.01)
        table = MethodComparison().table(runs)
        self.assertIn("Relative interval width", table[0]["Stopping criterion"])
        self.assertIn("|f′(x)|", table[1]["Stopping criterion"])
        self.assertEqual(
            OptimizationEngine().solve(self.CUBIC).analysis.method, "golden_section"
        )

    # // Function Name : test_problem_specific_bounded_ranking
    # // Description   : Exercise midpoint, endpoint, secant, monotone and general unimodal cases.
    # // Author        : Aditya Bhaskar Sanap
    def test_problem_specific_bounded_ranking(self):
        cases = (
            ("Minimize x^2+128/x over [2,6] tolerance 0.01", "bisection", 4),
            ("Maximize -(x-2)^2 over [0,4] tolerance 0.001", "bisection", 2),
            ("Minimize (x-3)^2 over [0,8] tolerance 0.01", "secant", 3),
            ("Maximize -(x-3)^2 over [0,8] tolerance 0.01", "secant", 3),
            ("Minimize x^2 over [0,4] tolerance 0.01", "bisection", 0),
            ("Minimize x+1 over [0,4] tolerance 0.01", "golden_section", 0),
            ("Minimize x^2+54/x over [2,5] tolerance 0.01", "golden_section", 3),
            ("Maximize 3+14*t-5*t^2 over [0,5] tolerance 0.001", "secant", 1.4),
        )
        for question, expected, answer in cases:
            with self.subTest(question=question):
                ranked = self.methods(question)
                self.assertEqual(ranked[0], expected)
                self.assertLessEqual(len(ranked), 3)
                run = OptimizationEngine().solve(question)
                self.assertEqual(run.analysis.method, expected)
                self.assertTrue(run.result.converged)
                self.assertAlmostEqual(run.result.solution[0], answer, delta=0.05)

    # // Function Name : test_bounded_solver_min_max_matrix
    # // Description   : Test all four bracketed optimizers on both objective signs and two tolerances.
    # // Author        : Aditya Bhaskar Sanap
    def test_bounded_solver_min_max_matrix(self):
        for goal, sign in (("Minimize", 1), ("Maximize", -1)):
            for tolerance in (0.01, 0.0001):
                question = f"{goal} {sign}*(x^2+54/x) over [2,5] tolerance {tolerance}"
                for method in ("golden_section", "interval_halving", "bisection", "secant"):
                    with self.subTest(goal=goal, tolerance=tolerance, method=method):
                        run = OptimizationEngine().solve(question, method_override=method)
                        self.assertTrue(run.result.converged)
                        self.assertAlmostEqual(run.result.solution[0], 3, delta=3 * tolerance)
                        self.assertAlmostEqual(
                            run.result.objective_value, sign * 27, delta=0.001
                        )
                        WorkedSteps.single_variable(MagicMock(), run)

    # // Function Name : test_all_scalar_examples
    # // Description   : Execute every bundled example and verify registry coverage.
    # // Author        : Aditya Bhaskar Sanap
    def test_all_scalar_examples(self):
        covered = set()
        for name, q in EXAMPLES.items():
            with self.subTest(name=name):
                run = OptimizationEngine().solve(q)
                covered.add(run.analysis.method)
                self.assertTrue(run.result.converged, run.result.message)
                self.assertIsNotNone(run.result.objective_value)
                self.assertTrue(self.methods(q))
        self.assertEqual(covered, set(REGISTRY))

    # // Function Name : test_bracketing_min_max
    # // Description   : Verify actual brackets contain the known optimizer; no final optimum claim.
    # // Author        : Aditya Bhaskar Sanap
    def test_bracketing_min_max(self):
        for goal, sign in (("minimize", 1), ("maximize", -1)):
            for extra, key in (("", "fixed_bracketing"), (" ratio 2", "variable_bracketing")):
                q = f"Find a promising interval to {goal} {sign}*(x-3)^2 over [0,8] delta 0.5{extra}"
                with self.subTest(q=q):
                    ranked = self.methods(q)
                    self.assertEqual(ranked[0], key)
                    self.assertEqual(set(ranked), {"fixed_bracketing", "variable_bracketing"})
                    run = OptimizationEngine().solve(q)
                    self.assertTrue(run.result.converged)
                    self.assertLessEqual(run.result.bracket[0], 3)
                    self.assertGreaterEqual(run.result.bracket[1], 3)
                    self.assertIn(
                        "not a final optimum",
                        StoppingCriteria.scalar(key, run.analysis.parameters),
                    )
                    table = MethodComparison().table(MethodComparison().compare(q, [key]))
                    self.assertEqual(table[0]["Status"], "Bracket found")
                    self.assertIsNone(table[0]["Gap to best observed"])

    # // Function Name : test_direct_search_min_max
    # // Description   : Validate each direct method for scalar and vector objectives, both signs.
    # // Author        : Aditya Bhaskar Sanap
    def test_direct_search_min_max(self):
        for goal, sign in (("Minimize", 1), ("Maximize", -1)):
            for f, start, optimum, expected in (
                ("(x-2)^2", "0", (2,), "univariate_search"),
                ("(x-2)^2+(y+1)^2", "(0,0)", (2, -1), "hooke_jeeves"),
            ):
                q = f"{goal} {sign}*({f}) with initial point {start} alpha=0.5 delta=0.1 tolerance=0.01 without derivatives"
                with self.subTest(goal=goal, f=f):
                    ranked = self.methods(q)
                    self.assertEqual(ranked[0], expected)
                    self.assertEqual(set(ranked), {"hooke_jeeves", "univariate_search"})
                    for method in ranked:
                        r = OptimizationEngine().solve(q, method_override=method).result
                        self.assertTrue(r.converged)
                        np.testing.assert_allclose(r.solution, optimum, atol=0.01)

    # // Function Name : test_newton_local_start_and_update_count
    # // Description   : Validate a locally smooth nonpolynomial and real count with tolerance.
    # // Author        : Aditya Bhaskar Sanap
    def test_newton_local_start_and_update_count(self):
        q = "Minimize x-2*log(x) with initial guess 1 tolerance 0.0001"
        self.assertEqual(self.methods(q), ("newton_raphson",))
        self.assertAlmostEqual(OptimizationEngine().solve(q).result.solution[0], 2, delta=0.001)
        result = NewtonRaphson().solve(
            expression="(x-4)^2", initial=2, tolerance=0.01, max_iterations=1
        )
        self.assertEqual(len(result.iterations), 1)
        self.assertAlmostEqual(result.iterations[0]["next_x"], 4)
        self.assertTrue(result.converged)
        self.assertAlmostEqual(result.solution[0], 4)

    # // Function Name : test_specific_stop_requirements
    # // Description   : Do not compare percentage and derivative accuracy as identical.
    # // Author        : Aditya Bhaskar Sanap
    def test_specific_stop_requirements(self):
        for interval in ("over [0,8]", "over (0,8)", "between 0 and 8"):
            q = f"Minimize (x-3)^2 {interval} accuracy 5%"
            with self.subTest(interval=interval):
                self.assertEqual(self.methods(q), ("golden_section", "interval_halving"))
                self.assertEqual(QuestionParameters.extract(q)["tolerance"], 0.05)
                self.assertFalse(
                    OptimizationAnalyzer().analyze(q, method_override="bisection").ready
                )
        q = "Minimize x^2+54/x over [2,5] with derivative tolerance 0.01"
        self.assertEqual(self.methods(q), ("bisection", "secant"))
        self.assertFalse(
            OptimizationAnalyzer().analyze(q, method_override="golden_section").ready
        )

    # // Function Name : test_ineligible_controls
    # // Description   : Avoid false recommendations with missing or invalid controls.
    # // Author        : Aditya Bhaskar Sanap
    def test_ineligible_controls(self):
        cases = (
            "Minimize x^2 over [-1,1]",
            "Minimize x^2 over [-1,1] tolerance -0.01",
            "Minimize x^2 over [-1,1] for 0 iterations",
            "Minimize x^2 over [-1,1] for 100001 iterations",
            "Minimize 1/x over [-1,1] tolerance 0.01",
            "Minimize (x^2-1)^2 over [-2,2] tolerance 0.01",
            "Maximize x^2 with initial guess 1 tolerance 0.01",
            "Minimize x^2+y^2 with initial point 1 alpha=0.5 delta=0.1 tolerance=0.01",
            "Find a promising interval to minimize x^2 over [-1,1] delta 3",
        )
        for q in cases:
            with self.subTest(q=q):
                self.assertFalse(self.methods(q))
                self.assertFalse(OptimizationAnalyzer().analyze(q).ready)
        for q in (
            "Minimize x^2 over [1,0] tolerance 0.01",
            "Minimize x^2 over [0,1] and [0,2] tolerance 0.01",
        ):
            with self.subTest(q=q), self.assertRaises(ValueError):
                self.methods(q)

    # // Function Name : test_intent_and_ai_integrity
    # // Description   : Explicit valid requests win; provider order and changed inputs do not.
    # // Author        : Aditya Bhaskar Sanap
    def test_intent_and_ai_integrity(self):
        self.assertEqual(self.methods(self.CUBIC + " using Bisection")[0], "bisection")
        self.assertEqual(
            self.methods(self.CUBIC + " without derivatives"),
            ("golden_section", "interval_halving"),
        )
        self.assertIsNone(MethodIntent.requested("Do not use Newton-Raphson", 2))
        self.assertIsNone(MethodIntent.requested("Compare Bisection and Secant", 2))
        for q, unit, methods in (
            (self.CUBIC, 2, ["bisection", "secant", "golden_section"]),
            (
                "Minimize x1^2+2*x2^2 with initial point (4,4) for 3 iterations",
                3,
                ["Steepest Descent Method"],
            ),
            (self.LP, 4, ["Simplex"]),
            (self.LP, 5, ["Graphical optimization"]),
        ):
            payload = {
                "question": "Minimize x^2 with initial guess 100 tolerance 0.9",
                "methods": methods,
                "missing": [],
            }
            with self.subTest(unit=unit):
                interpreted = QuestionAssistant(lambda _: json.dumps(payload)).interpret(
                    q, unit
                )
                self.assertEqual(interpreted.question, q)

    # // Function Name : test_gradient_quadratic_matrix
    # // Description   : Verify both gradient methods for equivalent min/max problems.
    # // Author        : Aditya Bhaskar Sanap
    def test_gradient_quadratic_matrix(self):
        solver = GradientSolver()
        cases = (
            ("Minimize x1^2+2*x2^2", "(4,4)", solver.METHODS[1], 0),
            ("Maximize 7-x1^2-2*x2^2", "(4,4)", solver.METHODS[1], 7),
            ("Minimize x1^2+x2^2", "(4,4)", solver.METHODS[0], 0),
            ("Minimize x1^2+2*x2^2", "(4,0)", solver.METHODS[0], 0),
        )
        for source, start, preferred, value in cases:
            with self.subTest(source=source, start=start):
                request = solver.parse(
                    f"{source} with initial point {start} and accuracy 0.0001"
                )
                _, rows = solver.analyze(request)
                self.assertEqual(
                    [row["Method"] for row in rows if row["Status"] == "Recommended"],
                    [preferred],
                )
                for method in solver.METHODS:
                    _, r, sign = solver.solve(request, method)
                    self.assertTrue(r["converged"])
                    self.assertAlmostEqual(float(sign * r["value"]), value, delta=1e-6)

    # // Function Name : test_gradient_fixed_and_invalid
    # // Description   : Check nonlinear local status, fixed count and failed descent conditions.
    # // Author        : Aditya Bhaskar Sanap
    def test_gradient_fixed_and_invalid(self):
        solver = GradientSolver()
        req = solver.parse("Minimize x1^2+2*x2^2 with initial point (4,4) for three iterations")
        self.assertIsNone(req["epsilon"])
        self.assertIn("3 requested updates", StoppingCriteria.gradient(req))
        for method in solver.METHODS:
            _, result, _ = solver.solve(req, method)
            self.assertLessEqual(len(result["rows"]), 3)
            self.assertTrue(result["converged"] or len(result["rows"]) == 3)
        for q in (
            "Minimize x1^2-x2^2 with initial point (0,1)",
            "Minimize x1^2-x2^2 with initial point (0,0)",
        ):
            _, rows = solver.analyze(solver.parse(q))
            self.assertTrue(all(row["Status"] == "Not applicable" for row in rows))
        req = solver.parse(solver.EXAMPLES["Exercise 3.9 Himmelblau"])
        _, rows = solver.analyze(req)
        self.assertTrue(all(row["Status"] == "Conditional" for row in rows))
        _, rows = solver.analyze(req, "Solve without derivatives")
        self.assertTrue(all(row["Status"] == "Not applicable" for row in rows))

    # // Function Name : test_constrained_intent_and_results
    # // Description   : Prefer visualization or tableau intent and verify independent solutions.
    # // Author        : Aditya Bhaskar Sanap
    def test_constrained_intent_and_results(self):
        model = LPIntegration.from_question(self.LP)
        for unit, intent, first in (
            (4, "", "Graphical optimization"),
            (5, "", "Simplex"),
            (4, "Solve with Simplex", "Simplex"),
            (5, "Use graphical method", "Graphical optimization"),
            (4, "Perform sensitivity analysis", "Simplex"),
            (5, "Show feasible region and corner points", "Graphical optimization"),
        ):
            with self.subTest(unit=unit, intent=intent):
                rows = LPIntegration.recommendations(model, unit, intent)
                self.assertEqual(WorkspaceUI.recommendations(MagicMock(), rows)[0], first)
        result = SimplexSolver().solve(model)
        graph = GraphicalSolver().solve(LPIntegration.graph_problem(model))
        self.assertAlmostEqual(result["objective"], 31.6)
        self.assertAlmostEqual(graph.value, 31.6)
        self.assertTrue(LPIntegration.compare(model)[1])

    # // Function Name : test_constrained_exclusions
    # // Description   : Verify nonlinear, unrestricted and higher-dimensional constraints.
    # // Author        : Aditya Bhaskar Sanap
    def test_constrained_exclusions(self):
        model = LinearProgram([1, 2, 3], [[1, 1, 1]], [6], ["<="])
        rows = LPIntegration.recommendations(model, 5, "Use graphical method")
        self.assertEqual(WorkspaceUI.recommendations(MagicMock(), rows), ("Simplex",))
        self.assertAlmostEqual(SimplexSolver().solve(model)["objective"], 18)
        for source, constraints in (
            ("(x1-1)^2+(x2-1)^2", "x1+x2<=4\nx1,x2>=0"),
            ("x1+x2", "x1+x2>=1"),
        ):
            p = ConstrainedProblem.parse("min", source, constraints)
            rows = LPIntegration.recommendations(p, 4, "Use Simplex")
            self.assertEqual(
                WorkspaceUI.recommendations(MagicMock(), rows), ("Graphical optimization",)
            )
            self.assertNotEqual(rows[0]["Applicability"], "Not applicable")

    # // Function Name : test_lp_min_max_statuses
    # // Description   : Compare optimal, infeasible and unbounded linear models.
    # // Author        : Aditya Bhaskar Sanap
    def test_lp_min_max_statuses(self):
        for model in (
            LinearProgram([3, 2], [[1, 1]], [4], [">="], "min"),
            LinearProgram([3, 2], [[1, 1]], [4], ["<="], "max"),
            LinearProgram([1, 1], [[1, 1], [1, 1]], [1, 2], ["<=", ">="], "max"),
            LinearProgram([1, 1], [[1, 1]], [1], [">="], "max"),
        ):
            with self.subTest(model=model):
                table, agree = LPIntegration.compare(model)
                self.assertTrue(agree, table)
                self.assertTrue(all("Stopping criterion" in row for row in table))

    # // Function Name : test_reported_question_ui
    # // Description   : Verify manual and contradictory mocked-AI ranking on the real Streamlit app.
    # // Author        : Aditya Bhaskar Sanap
    def test_reported_question_ui(self):
        from streamlit.testing.v1 import AppTest
        from optimization_solver.learning.navigation import UnitNavigation

        for ai in (False, True):
            with (
                self.subTest(ai=ai),
                patch.dict(os.environ, {"OM_LLM_API_KEY": "test", "OM_LLM_MODEL": "mock"}),
                patch.object(
                    QuestionAssistant,
                    "_request",
                    return_value=json.dumps(
                        {
                            "question": self.CUBIC + " using Bisection",
                            "methods": ["bisection", "secant", "golden_section"],
                            "missing": [],
                        }
                    ),
                ),
            ):
                app = AppTest.from_file(
                    str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60
                ).run()
                app.sidebar.radio(key="nav_unit").set_value(UnitNavigation.UNITS[1]).run()
                app.text_area(key="question").set_value(self.CUBIC).run()
                if ai:
                    app.button(key="u2_ai_understand").click().run()
                    next(
                        w for w in app.checkbox if w.label.startswith("I have checked")
                    ).check().run()
                app.button(key="u2_analyze").click().run()
                self.assertFalse(app.exception)
                method = next(w for w in app.selectbox if w.label == "Method to solve")
                self.assertEqual(
                    method.options, ["Golden Section Search", "Bisection", "Interval Halving"]
                )
                app.button(key="u2_solve").click().run()
                self.assertFalse(app.exception)
                run = app.session_state["completed"][2][0]
                self.assertEqual(run.analysis.method, "golden_section")
                self.assertEqual(len(run.result.iterations), 10)


if __name__ == "__main__":
    unittest.main()
