"""Regression checks for analytical curvature and interactive chord samples."""

import unittest
from unittest.mock import Mock
from optimization_solver.learning.labs import LearningModels, VisualLabs


class ConvexityTests(unittest.TestCase):
    """Check all three functions and their interval classifications."""

    # // Function Name : test_curvature
    # // Description   : Verify interval curvature and sample inequality independently.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_curvature(self):
        """Exercise positive, negative, crossing and degenerate intervals."""
        for kind, a, b, expected, relation in [
            ("Quadratic (1.11)", -3, 3, "Strictly convex", "below"),
            ("Projectile (1.4)", 0, 3, "Strictly concave", "above"),
            ("Cubic (1.12)", -3, 0, "Strictly concave", "above"),
            ("Cubic (1.12)", 0, 3, "Strictly convex", "below"),
            ("Cubic (1.12)", -3, 3, "Neither convex nor concave", "equal"),
            ("Cubic (1.12)", -1, 3, "Neither convex nor concave", "below"),
            ("Cubic (1.12)", -3, 1, "Neither convex nor concave", "above"),
        ]:
            with self.subTest(kind=kind, a=a, b=b):
                result = LearningModels.curvature(kind, a, b, 0.5)
                self.assertEqual(result[1], expected)
                self.assertEqual(result[-1], relation)
                for t in (0, 1):
                    self.assertEqual(LearningModels.curvature(kind, a, b, t)[-1], "equal")
                self.assertEqual(LearningModels.curvature(kind, a, a, 0.5)[-1], "equal")
                self.assertEqual(LearningModels.curvature(kind, b, a, 0.5)[1:], result[1:])

    # // Function Name : test_ui
    # // Description   : Verify classification messages and retained graphs.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_ui(self):
        """Render every function using the actual plotting code."""
        for kind, expected in [
            ("Quadratic (1.11)", "Strictly convex"),
            ("Projectile (1.4)", "Strictly concave"),
            ("Cubic (1.12)", "Neither convex nor concave"),
        ]:
            st = Mock()
            st.radio.side_effect = lambda label, options, **kw: (
                kind if label == "Function" else options[0]
            )
            st.slider.side_effect = lambda label, lo, hi, value, **kw: value
            VisualLabs().convexity(st)
            self.assertIn(expected, str(st.write.call_args_list))
            self.assertEqual(st.plotly_chart.call_count, 4)
            for call in st.plotly_chart.call_args_list:
                call.args[0].to_json()
