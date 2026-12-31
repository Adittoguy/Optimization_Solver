"""Acceptance checks for algebraic input, actual worked steps and AI isolation."""

import json
import os
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
from app import EXAMPLES
from optimization_solver.engine import OptimizationEngine
from optimization_solver.learning.gradient_solver import GradientSolver
from optimization_solver.learning.navigation import UnitNavigation
from optimization_solver.learning.unit5 import EXAMPLES as LP_EXAMPLES
from optimization_solver.linear_programming import LinearProgram, SimplexSolver
from optimization_solver.lp_integration import LPIntegration
from optimization_solver.question_assistant import QuestionAssistant
from optimization_solver.worked_steps import WorkedSteps
from optimization_solver.workspace_ui import WorkspaceUI


class ProfessionalWorkspaceTests(unittest.TestCase):
    """Check new presentation logic against deterministic backend results."""

    # // Function Name : test_algebraic_presets_roundtrip
    # // Description   : See function implementation.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def test_algebraic_presets_roundtrip(self):
        for name, (goal, c, A, b, senses) in LP_EXAMPLES.items():
            with self.subTest(name=name):
                objective, constraints = WorkspaceUI.lp_input(c, A, b, senses)
                model = LPIntegration.from_question(
                    WorkspaceUI.question(goal, objective, constraints)
                )
                np.testing.assert_allclose(model.c, c)
                np.testing.assert_allclose(model.A, A)
                np.testing.assert_allclose(model.b, b)
                self.assertEqual(model.senses, tuple(senses))
                result = SimplexSolver().solve(model)
                original = SimplexSolver().solve(LinearProgram(c, A, b, senses, goal))
                self.assertEqual(result["status"], original["status"])
                if result["objective"] is not None:
                    self.assertAlmostEqual(result["objective"], original["objective"])

    # // Function Name : test_worked_steps_for_every_method
    # // Description   : See function implementation.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def test_worked_steps_for_every_method(self):
        for name, question in EXAMPLES.items():
            with self.subTest(name=name):
                run = OptimizationEngine().solve(question)
                st = MagicMock()
                snapshot = repr(run.internal_result.iterations)
                WorkedSteps.single_variable(st, run)
                st.subheader.assert_called_with("First iteration — worked solution")
                self.assertTrue(st.latex.called)
                self.assertEqual(snapshot, repr(run.internal_result.iterations))

    # // Function Name : test_bisection_calculation
    # // Description   : See function implementation.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def test_bisection_calculation(self):
        run = OptimizationEngine().solve(EXAMPLES["Bisection"])
        row = run.internal_result.iterations[0]
        self.assertEqual(row["x"], 3.5)
        st = MagicMock()
        WorkedSteps.single_variable(st, run)
        formulas = " ".join(str(c.args[0]) for c in st.latex.call_args_list)
        self.assertIn("3.5", formulas)
        self.assertIn(r"\frac{2+(5)}{2}", formulas)

    # // Function Name : test_direct_trials_record_actual_evaluations
    # // Description   : See function implementation.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def test_direct_trials_record_actual_evaluations(self):
        for name in ("Univariate Search", "Hooke-Jeeves"):
            result = OptimizationEngine().solve(EXAMPLES[name]).internal_result
            self.assertTrue(result.first_trials)
            for trial in result.first_trials:
                x, y = trial["Trial"]
                self.assertAlmostEqual(trial["Objective"], (x - 2) ** 2 + (y + 1) ** 2)

    # // Function Name : test_simplex_first_pivot_matches_next_tableau
    # // Description   : See function implementation.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def test_simplex_first_pivot_matches_next_tableau(self):
        model = LinearProgram([4, 1], [[2, 1], [7, 1]], [20, 49], ["<=", "<="])
        history = SimplexSolver().solve(model)["history"]
        st = MagicMock()
        with patch(
            "optimization_solver.worked_steps.display_frame", side_effect=lambda frame: frame
        ):
            WorkedSteps.simplex(st, history)
        after = st.dataframe.call_args.args[0].to_numpy()
        np.testing.assert_allclose(after, history[1]["tableau"])

    # // Function Name : test_gradient_explicit_method
    # // Description   : See function implementation.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def test_gradient_explicit_method(self):
        question = "Minimize x1^2+x2^2 with initial point (2,2) using Steepest Descent"
        request = GradientSolver().parse(question)
        self.assertEqual(request["method"], "Steepest Descent Method")

    # // Function Name : test_llm_schema_and_no_solver_call
    # // Description   : See function implementation.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def test_llm_schema_and_no_solver_call(self):
        proposal = {
            "question": EXAMPLES["Bisection"],
            "methods": ["bisection", "secant"],
            "missing": [],
        }
        transport = MagicMock(return_value=json.dumps(proposal))
        with patch.object(OptimizationEngine, "solve") as solve:
            interpretation = QuestionAssistant(transport).interpret("question from student", 2)
        solve.assert_not_called()
        self.assertEqual(interpretation.question, proposal["question"])
        self.assertEqual(interpretation.methods, ("bisection", "secant"))
        messages = transport.call_args.args[0]
        self.assertEqual(messages[-1]["content"], "question from student")
        self.assertIn("Never invent", messages[0]["content"])

    # // Function Name : test_invalid_or_missing_interpretation
    # // Description   : See function implementation.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def test_invalid_or_missing_interpretation(self):
        for raw in [
            "garbage",
            "[]",
            json.dumps({"question": "x", "methods": ["arbitrary-code"], "missing": []}),
            json.dumps({"question": "x", "methods": [], "missing": [], "answer": 5}),
            json.dumps({"question": "x", "methods": [42], "missing": []}),
        ]:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                QuestionAssistant(lambda _: raw).interpret("problem", 2)
        missing = QuestionAssistant(
            lambda _: json.dumps(
                {"question": "invented", "methods": ["bisection"], "missing": ["bounds"]}
            )
        ).interpret("problem", 2)
        self.assertEqual(missing.question, "")
        self.assertEqual(missing.methods, ())

    # // Function Name : test_ranking_excludes_invalid_and_caps_at_three
    # // Description   : See function implementation.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def test_ranking_excludes_invalid_and_caps_at_three(self):
        self.assertEqual(
            QuestionAssistant.rank(["a", "b", "c", "d"], ["unknown", "d", "d", "b"]),
            ("d", "b", "a"),
        )
        self.assertEqual(QuestionAssistant.rank(["a"], ["b"]), ("a",))

    # // Function Name : test_cross_unit_interpretation
    # // Description   : Ensure routing cannot recommend methods outside its selected chapter.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def test_cross_unit_interpretation(self):
        payload = {
            "unit": 5,
            "question": "Maximize x1+x2\nSubject to\nx1+x2<=2",
            "methods": ["Simplex"],
            "missing": [],
        }
        result = QuestionAssistant(lambda _: json.dumps(payload)).interpret("A word problem")
        self.assertEqual(result.unit, 5)
        payload["methods"] = ["bisection"]
        with self.assertRaises(ValueError):
            QuestionAssistant(lambda _: json.dumps(payload)).interpret("A word problem")

    # // Function Name : test_optional_configuration
    # // Description   : See function implementation.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def test_optional_configuration(self):
        with patch.dict(os.environ, {"OM_LLM_API_KEY": "", "OM_LLM_MODEL": ""}, clear=True):
            self.assertFalse(QuestionAssistant.configured())


class ProfessionalUIIntegrationTests(unittest.TestCase):
    """Use real Streamlit reruns to verify navigation, inputs and solver selection."""

    # // Function Name : setUpClass
    # // Description   : See function implementation.
    # // Input         : cls
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    @classmethod
    def setUpClass(cls):
        try:
            from streamlit.testing.v1 import AppTest
        except ImportError:
            raise unittest.SkipTest("Streamlit unavailable")
        cls.AppTest = AppTest

    # // Function Name : app
    # // Description   : See function implementation.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def app(self):
        return self.AppTest.from_file(
            str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60
        ).run()

    # // Function Name : test_units_and_equation_inputs
    # // Description   : See function implementation.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def test_units_and_equation_inputs(self):
        app = self.app()
        self.assertEqual(app.sidebar.radio(key="nav_unit").value, UnitNavigation.UNITS[0])
        for index, name in enumerate(UnitNavigation.UNITS):
            app.sidebar.radio(key="nav_unit").set_value(name).run()
            self.assertFalse(app.exception, name)
            self.assertEqual(app.title[0].value, name)
            radio = app.radio(key=f"u{index+1}_workspace")
            self.assertEqual(radio.label, "Workspace")
            self.assertIn("Learn the Methods", radio.options)
        app.sidebar.radio(key="nav_unit").set_value(UnitNavigation.UNITS[4]).run()
        self.assertEqual(app.radio(key="u5_mode").value, "Natural language")
        app.radio(key="u5_mode").set_value("Structured input").run()
        self.assertIn("Objective expression", [w.label for w in app.text_input])
        self.assertIn("Constraints (one per line)", [w.label for w in app.text_area])
        app.sidebar.selectbox(key="u5_example").set_value("Simplex example 1").run()
        app.button(key="u5_solve").click().run()
        self.assertFalse(app.exception)
        self.assertAlmostEqual(app.session_state["u5_result"][2]["objective"], 31.6)
        self.assertIn("First iteration — worked solution", [h.value for h in app.subheader])
        self.assertEqual(
            [t.label for t in app.tabs],
            ["Analysis", "Iterations", "Graphs", "Sensitivity", "Downloads"],
        )
        # Editing an input hides the old result.
        objective = next(w for w in app.text_input if w.label == "Objective expression")
        objective.set_value("x1+x2").run()
        self.assertFalse(app.exception)
        self.assertFalse(app.tabs)

    # // Function Name : test_graphical_and_lp_natural_language_defaults
    # // Description   : Verify the default, manual input switch and corrected product-mix model.
    # // Author        : Aditya Bhaskar Sanap
    def test_graphical_and_lp_natural_language_defaults(self):
        app = self.app()
        for unit in (4, 5):
            with self.subTest(unit=unit):
                app.sidebar.radio(key="nav_unit").set_value(UnitNavigation.UNITS[unit - 1]).run()
                self.assertFalse(app.exception)
                radio_key = f"u{unit}_mode"
                self.assertEqual(app.radio(key=radio_key).value, "Natural language")
                self.assertIn("Optimization question", [w.label for w in app.text_area])
                app.radio(key=radio_key).set_value("Structured input").run()
                self.assertFalse(app.exception)
                self.assertEqual(app.radio(key=radio_key).value, "Structured input")
                self.assertIn("Objective expression", [w.label for w in app.text_input])
                self.assertIn("Constraints (one per line)", [w.label for w in app.text_area])
                app.radio(key=radio_key).set_value("Natural language").run()
                self.assertFalse(app.exception)
                self.assertIn("Optimization question", [w.label for w in app.text_area])
                if unit == 4:
                    next(w for w in app.text_area if w.label == "Optimization question").set_value(
                        "Maximize 5*x1+4*x2\nSubject to\n" "6*x1+4*x2<=24\nx1+2*x2<=6\nx1,x2>=0"
                    ).run()
                    app.button(key="u4_solve").click().run()
                    self.assertFalse(app.exception)
                    self.assertAlmostEqual(app.session_state["u4_geo_model"][1].value, 21)
                else:
                    self.assertEqual(
                        app.sidebar.selectbox(key="u5_example").value,
                        "Product mix (§5.1, corrected)",
                    )
                    self.assertFalse(any("80% sales condition" in w.value for w in app.info))
                    app.button(key="u5_solve").click().run()
                    self.assertFalse(app.exception)
                    self.assertFalse(any("80% sales condition" in w.value for w in app.info))
                    _, model, result, _ = app.session_state["u5_result"]
                    np.testing.assert_allclose(model.A[1], [-0.2, 0.8])
                    self.assertEqual(model.b[1], 0)
                    np.testing.assert_allclose(result["point"], [80, 20])
                    self.assertAlmostEqual(result["objective"], 2600)

    # // Function Name : test_unit2_top_three_and_explicit_newton
    # // Description   : See function implementation.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def test_unit2_top_three_and_explicit_newton(self):
        app = self.app()
        app.sidebar.radio(key="nav_unit").set_value(UnitNavigation.UNITS[1]).run()
        app.button(key="u2_analyze").click().run()
        method = next(w for w in app.selectbox if w.label == "Method to solve")
        self.assertEqual(len(method.options), 3)
        self.assertNotIn("Recommendation priority", [w.label for w in app.radio])
        app.button(key="u2_solve").click().run()
        self.assertFalse(app.exception)
        self.assertIn("First iteration — worked solution", [h.value for h in app.subheader])
        app.text_area(key="question").set_value(EXAMPLES["Newton-Raphson"]).run()
        app.button(key="u2_analyze").click().run()
        method = next(w for w in app.selectbox if w.label == "Method to solve")
        self.assertIn("Newton–Raphson", method.options)
        app.button(key="u2_solve").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(app.session_state["completed"][2][0].result.converged)

    # // Function Name : test_ai_requires_review_then_uses_local_algorithm
    # // Description   : See function implementation.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def test_ai_requires_review_then_uses_local_algorithm(self):
        proposal = {
            "question": EXAMPLES["Bisection"],
            "methods": ["bisection", "newton_raphson", "secant"],
            "missing": [],
        }
        with (
            patch.dict(os.environ, {"OM_LLM_API_KEY": "test", "OM_LLM_MODEL": "mock"}),
            patch.object(
                QuestionAssistant, "_request", return_value=json.dumps(proposal)
            ) as provider,
        ):
            app = self.app()
            app.sidebar.radio(key="nav_unit").set_value(UnitNavigation.UNITS[1]).run()
            app.text_area(key="question").set_value(
                "Find the minimum of the stated rational function."
            ).run()
            app.button(key="u2_ai_understand").click().run()
            self.assertFalse(app.exception)
            self.assertEqual(provider.call_count, 1)
            self.assertNotIn("completed", app.session_state)
            confirmation = next(w for w in app.checkbox if w.label.startswith("I have checked"))
            confirmation.check().run()
            app.button(key="u2_analyze").click().run()
            method = next(w for w in app.selectbox if w.label == "Method to solve")
            self.assertNotIn("Newton–Raphson", method.options)
            app.button(key="u2_solve").click().run()
            self.assertFalse(app.exception)
            result = app.session_state["completed"][2][0]
            self.assertEqual(result.analysis.method, "golden_section")
            self.assertAlmostEqual(result.result.objective_value, 27, places=3)
            self.assertEqual(provider.call_count, 1)

    # // Function Name : test_global_assistant_routes_to_unit5
    # // Description   : Test cross-unit routing, input review, local solution and method ordering.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def test_global_assistant_routes_to_unit5(self):
        question = "Maximize 4*x1+x2\nSubject to\n2*x1+x2<=20\n7*x1+x2<=49\nx1,x2>=0"
        payload = {
            "unit": 5,
            "question": question,
            "methods": ["Simplex", "Graphical optimization"],
            "missing": [],
        }
        with (
            patch.dict(os.environ, {"OM_LLM_API_KEY": "test", "OM_LLM_MODEL": "mock"}),
            patch.object(
                QuestionAssistant, "_request", return_value=json.dumps(payload)
            ) as provider,
        ):
            app = self.app()
            app.sidebar.text_area(key="om_global_question").set_value("Optimize production").run()
            app.sidebar.button(key="om_global_interpret").click().run()
            self.assertFalse(app.exception)
            self.assertEqual(app.sidebar.radio(key="nav_unit").value, UnitNavigation.UNITS[0])
            app.sidebar.button(key="om_global_open").click().run()
            self.assertFalse(app.exception)
            self.assertEqual(app.sidebar.radio(key="nav_unit").value, UnitNavigation.UNITS[4])
            self.assertEqual(app.radio(key="u5_mode").value, "Natural language")
            self.assertEqual(
                next(w for w in app.text_area if w.label == "Optimization question").value,
                question,
            )
            app.button(key="u5_solve").click().run()
            self.assertFalse(app.exception)
            self.assertAlmostEqual(app.session_state["u5_result"][2]["objective"], 31.6)
            self.assertEqual(provider.call_count, 1)


if __name__ == "__main__":
    unittest.main()
