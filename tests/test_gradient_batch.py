"""Batch 1 numerical and simulated UI checks."""

import unittest
from unittest.mock import Mock
import sympy as sp
from optimization_solver.learning.gradient import GradientProblem
from optimization_solver.learning.gradient_labs import GradientLabs


class GradientBatchTests(unittest.TestCase):
    """Validate textbook calculations and rendering paths."""

    # // Function Name : test_directions
    # // Description   : Check both corrected textbook directional derivatives.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_directions(self):
        """Check both corrected textbook directional derivatives."""
        for (source, x, d), expected in zip(GradientLabs.PRESETS["3.1"], [8, -11.2]):
            p = GradientProblem(source, 2)
            c, dot = p.direction(list(map(float, x.split(","))), list(map(float, d.split(","))))
            self.assertAlmostEqual(float(dot), expected)

    # // Function Name : test_line_examples
    # // Description   : Verify exact roots and positive curvature for both examples.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_line_examples(self):
        """Verify exact roots and positive curvature for both examples."""
        for (source, x, d), expected in zip(
            GradientLabs.PRESETS["3.2"], [sp.Rational(85, 37), sp.Rational(1, 2)]
        ):
            p = GradientProblem(source, len(x.split(",")))
            r = p.line_search(list(map(float, x.split(","))), list(map(float, d.split(","))))
            self.assertEqual(r["alpha"], expected)
            self.assertEqual(r["residual"], 0)
            self.assertGreater(r["curvature"], 0)

    # // Function Name : test_steepest_examples
    # // Description   : Check first steps, descent and final gradient accuracy.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_steepest_examples(self):
        """Check first steps, descent and final gradient accuracy."""
        for (source, x, _), alpha, count in zip(
            GradientLabs.PRESETS["3.3"], [sp.Rational(1, 4), sp.Rational(5, 28)], [11, 5]
        ):
            p = GradientProblem(source, 2)
            r = p.steepest(list(map(float, x.split(","))))
            self.assertTrue(r["converged"])
            self.assertLessEqual(r["norm"], 0.09)
            self.assertEqual(len(r["rows"]), count)
            self.assertEqual(r["rows"][0]["alpha"], alpha)
            for row in r["rows"]:
                self.assertLess(row["value"], p.value(row["point"]))
                self.assertEqual(row["residual"], 0)
                self.assertGreater(row["curvature"], 0)

    # // Function Name : test_stationary_and_limit
    # // Description   : Stop without artificial iterations at stationary points or iteration cap.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_stationary_and_limit(self):
        """Stop without artificial iterations at stationary points or iteration cap."""
        p = GradientProblem("x1^2+x2^2", 2)
        self.assertEqual(len(p.steepest([0, 0])["rows"]), 0)
        self.assertEqual(len(p.steepest([2, 2])["rows"]), 1)
        self.assertFalse(
            GradientProblem("3*x1^2+x2^2", 2).steepest([4, 4], 0.09, 1)["converged"]
        )

    # // Function Name : test_invalid
    # // Description   : Reject unsupported expressions, dimensions and invalid line searches.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_invalid(self):
        """Reject unsupported expressions, dimensions and invalid line searches."""
        for source in ["sin(x1)", "x3^2", "x1^8"]:
            with self.assertRaises(ValueError):
                GradientProblem(source, 2)
        p = GradientProblem("x1^2", 1)
        with self.assertRaises(ValueError):
            p.line_search([1], [1])
        with self.assertRaises(ValueError):
            p.direction([1, 2], [1])
        with self.assertRaises(ValueError):
            GradientProblem("-x1^2", 1).line_search([1], [1])
        with self.assertRaises(ValueError):
            p.steepest([1], 0)

    # // Function Name : test_quartic
    # // Description   : Check a nonquadratic analytical stationary step.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_quartic(self):
        """Check a nonquadratic analytical stationary step."""
        p = GradientProblem("x1^4+x1^2", 1)
        r = p.steepest([2])
        self.assertTrue(r["converged"])
        self.assertAlmostEqual(float(r["point"][0]), 0, places=7)

    # // Function Name : test_ui
    # // Description   : Render both presets in each section and serialize every Plotly chart.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_ui(self):
        """Render both presets in each section and serialize every Plotly chart."""
        for section in ["Introduction", "3.1", "3.2", "3.3"]:
            for idx in [0, 1]:
                st = Mock()
                st.expander.side_effect = lambda *a, **kw: __import__(
                    "contextlib"
                ).nullcontext()
                st.radio.side_effect = lambda label, options, **kw: options[idx]
                st.slider.side_effect = lambda label, lo, hi, value, **kw: value
                st.text_input.side_effect = lambda label, value, **kw: value
                st.number_input.side_effect = lambda label, **kw: kw["value"]
                st.checkbox.return_value = True
                st.selectbox.side_effect = lambda label, options, **kw: options[0]
                GradientLabs().render(st, section)
                st.error.assert_not_called()
                self.assertGreater(st.plotly_chart.call_count, 0)
                keys = []
                for call in st.plotly_chart.call_args_list:
                    call.args[0].to_json()
                    keys.append(call.kwargs["key"])
                self.assertEqual(len(keys), len(set(keys)))
