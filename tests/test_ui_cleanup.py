"""UI regression: preserve mathematical content without redundant disclosure panels."""

import ast
from pathlib import Path
import unittest
from unittest.mock import MagicMock, patch

import numpy as np

from optimization_solver.learning.navigation import UnitNavigation
from optimization_solver.linear_programming import LinearProgram, SimplexSolver
from optimization_solver.worked_steps import WorkedSteps

ROOT = Path(__file__).resolve().parents[1]


class UICleanupTests(unittest.TestCase):
    """Check the rendered controls and complete recorded mathematical history."""

    # // Function Name : test_only_functional_expanders_remain
    # // Description   : Audit every production Python file for redundant expanders.
    # // Author        : Aditya Bhaskar Sanap
    def test_only_functional_expanders_remain(self):
        labels = []
        for path in [ROOT / "app.py", *(ROOT / "optimization_solver").rglob("*.py")]:
            for node in ast.walk(ast.parse(path.read_text())):
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "expander"
                ):
                    self.assertTrue(
                        node.args and isinstance(node.args[0], ast.Constant), str(path)
                    )
                    labels.append(node.args[0].value)
        self.assertEqual(set(labels), {"Advanced settings", "Question assistant"})
        self.assertEqual(labels.count("Question assistant"), 1)

    # // Function Name : test_all_simplex_tableaux_accessible
    # // Description   : Verify slider selection preserves every exact recorded tableau and ratio table.
    # // Author        : Aditya Bhaskar Sanap
    def test_all_simplex_tableaux_accessible(self):
        model = LinearProgram([4, 1], [[2, 1], [7, 1]], [20, 49], ["<=", "<="])
        history = SimplexSolver().solve(model)["history"]
        self.assertGreater(len(history), 1)
        for step, row in enumerate(history, 1):
            st = MagicMock()
            st.slider.return_value = step
            with patch(
                "optimization_solver.worked_steps.display_frame",
                side_effect=lambda frame: frame,
            ):
                WorkedSteps.tableau_history(st, history, key="test")
            st.slider.assert_called_once_with("Inspect tableau", 1, len(history), 1, key="test")
            self.assertEqual(len(st.dataframe.call_args_list[0].args[0]), len(history))
            np.testing.assert_allclose(
                st.dataframe.call_args.args[0].to_numpy(), row["tableau"]
            )
            self.assertEqual(st.table.call_count, int("pivot" in row))
            st.expander.assert_not_called()
        for rows in ([], history[:1]):
            st = MagicMock()
            WorkedSteps.tableau_history(st, rows)
            st.slider.assert_not_called()
            st.expander.assert_not_called()

    # // Function Name : test_real_workspaces_and_solved_results
    # // Description   : Navigate all five units with the assistant enabled and verify simplified results.
    # // Author        : Aditya Bhaskar Sanap
    def test_real_workspaces_and_solved_results(self):
        from streamlit.testing.v1 import AppTest

        with patch.dict("os.environ", {"OM_LLM_API_KEY": "dummy", "OM_LLM_MODEL": "mock"}):
            app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
            for index, unit in enumerate(UnitNavigation.UNITS, 1):
                app.sidebar.radio(key="nav_unit").set_value(unit).run()
                self.assertFalse(app.exception, unit)
                choices = tuple(app.radio(key=f"u{index}_workspace").options)
                for workspace in choices:
                    app.radio(key=f"u{index}_workspace").set_value(workspace).run()
                    self.assertFalse(app.exception, (unit, workspace))
                if index == 1:
                    continue
                app.radio(key=f"u{index}_workspace").set_value("Numerical Solver").run()
                if index in (2, 3):
                    app.button(key=f"u{index}_analyze").click().run()
                app.button(key=f"u{index}_solve").click().run()
                self.assertFalse(app.exception, unit)
                self.assertIn("Analysis", [tab.label for tab in app.tabs], unit)
                labels = [element.label for element in app.get("expander")]
                self.assertTrue(
                    set(labels) <= {"Question assistant", "Advanced settings"}, (unit, labels)
                )
                if index == 2:
                    files = app.session_state["completed"][2][1]
                    download_labels = [item.proto.label for item in app.get("download_button")]
                    self.assertEqual(len(download_labels), len(files))
                    self.assertEqual(len(set(download_labels)), len(files))
                if index == 5:
                    result = app.session_state["u5_result"][2]
                    history = result["history"]
                    if len(history) > 1:
                        app.slider(key="u5_tableau_history").set_value(len(history)).run()
                        self.assertFalse(app.exception)
                        self.assertTrue(
                            any(f"Tableau {len(history)}" in m.value for m in app.markdown)
                        )
                        self.assertEqual(
                            app.session_state["u5_result"][2]["objective"], result["objective"]
                        )
