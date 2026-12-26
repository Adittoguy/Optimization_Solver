"""Regression checks for consistent student-facing presentation."""

import unittest
import ast
from pathlib import Path
from unittest.mock import MagicMock
from optimization_solver.learning.navigation import UnitNavigation
from optimization_solver.ui_components import record_table


class FinalPresentationTests(unittest.TestCase):
    """Check heading labels and structured display."""

    # // Function Name : test_titles
    # // Description   : Verify matching navigation and page titles.
    # // Input         : None
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_titles(self):
        """Require one canonical title for each unit."""
        root = Path(__file__).resolve().parents[1]
        files = [
            "optimization_solver/learning/unit1.py",
            "app.py",
            "optimization_solver/learning/unit3.py",
            "optimization_solver/learning/unit4.py",
            "optimization_solver/learning/unit5.py",
        ]
        for name, path in zip(UnitNavigation.UNITS, files):
            tree = ast.parse((root / path).read_text())
            titles = [
                n.args[0].value
                for n in ast.walk(tree)
                if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute)
                and n.func.attr == "title"
                and n.args
                and isinstance(n.args[0], ast.Constant)
            ]
            self.assertIn(name, titles)
            self.assertFalse(name.startswith("Unit "))

    # // Function Name : test_tables
    # // Description   : Verify compact parameter display without JSON.
    # // Input         : None
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_tables(self):
        """Ensure small numbers and nested values remain readable."""
        st = MagicMock()
        record_table(st, {"point": (1, 2), "residual": 2e-17})
        rows = st.table.call_args.args[0]
        self.assertEqual(rows[0]["Value"], "(1, 2)")
        self.assertEqual(rows[1]["Value"], "2e-17")
        st.json.assert_not_called()

    # // Function Name : test_no_json
    # // Description   : Detect explicit raw JSON UI calls.
    # // Input         : None
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_no_json(self):
        """Keep machine-readable exports separate from display."""
        root = Path(__file__).resolve().parents[1]
        for path in [root / "app.py", *(root / "optimization_solver").rglob("*.py")]:
            for node in ast.walk(ast.parse(path.read_text())):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                    self.assertNotEqual(node.func.attr, "json", str(path))
