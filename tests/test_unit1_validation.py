"""Chapter 1 mathematical and simulated rendering acceptance checks."""

import math
import unittest
from unittest.mock import MagicMock
import numpy as np
from optimization_solver.learning.labs import LearningModels, VisualLabs
from optimization_solver.learning.unit1 import UnitOneLab


class UnitOneValidation(unittest.TestCase):
    """Check numerical invariants and every registered learning route."""

    # // Function Name : test_box_grid
    # // Description   : Compare analytic optimum with dense samples.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_box_grid(self):
        """Check all combinations of representative sheet sizes."""
        for w in (2, 5, 7, 12):
            for b in (2, 5, 7, 12):
                _, x = LearningModels.box(w, b, 0)
                self.assertTrue(0 < x < min(w, b) / 2)
                z = np.linspace(0, min(w, b) / 2, 1001)
                self.assertGreaterEqual(
                    LearningModels.box(w, b, x)[0] + 1e-9, max(z * (w - 2 * z) * (b - 2 * z))
                )

    # // Function Name : test_counts
    # // Description   : Check symmetric and directed tour counts.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_counts(self):
        """Validate every supported city count."""
        for n in range(2, 101):
            self.assertEqual(LearningModels.tours(n, False), math.factorial(n - 1))
            self.assertEqual(
                LearningModels.tours(n), math.factorial(n - 1) // (2 if n > 2 else 1)
            )

    # // Function Name : test_render_routes
    # // Description   : Exercise topics and alternate widget choices.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_render_routes(self):
        """Serialize real figures and check all widget keys per render."""
        scenarios = [(topic, {}) for topic in UnitOneLab.TOPICS]
        scenarios += [
            ("Local & Global Optima", {"u1_ext": v})
            for v in ("Cubic (1.12)", "Projectile (1.4)")
        ]
        scenarios += [
            ("Convexity", {"u1_cv": v, "u1_set_kind": "Annulus (ring)"})
            for v in ("Projectile (1.4)", "Cubic (1.12)")
        ]
        scenarios += [
            ("Continuous, Discrete & Mixed Variables", {"u1_var": v})
            for v in ("Discrete", "Mixed")
        ]
        scenarios += [
            ("Practice Exercises", {"u1_exercise": v})
            for v in (
                "1.3 / 1.15 Tour counts",
                "1.4 / 1.11 / 1.12 Functions",
                "1.5 Cylinder",
                "1.6 Truck profit",
                "1.13 Dumping box",
                "1.14 TV production",
            )
        ]
        scenarios += [("Problem Formulation", {"u1_bcut": v}) for v in (0.0, 1.0)]
        for topic, overrides in scenarios:
            with self.subTest(topic=topic, overrides=overrides):
                st = MagicMock()
                st.session_state = {}
                st.sidebar.radio.return_value = topic
                st.slider.side_effect = lambda label, lo, hi, value=None, **kw: overrides.get(
                    kw.get("key"), st.session_state.get(kw.get("key"), value)
                )
                st.radio.side_effect = lambda label, options, **kw: overrides.get(
                    kw.get("key"), options[0]
                )
                st.selectbox.side_effect = st.radio.side_effect
                st.select_slider.side_effect = lambda label, options, **kw: options[0]
                st.number_input.return_value = 50
                st.checkbox.return_value = True
                UnitOneLab().render(st)
                keys = [c.kwargs["key"] for c in st.mock_calls if "key" in c.kwargs]
                self.assertEqual(len(keys), len(set(keys)))
                for call in st.plotly_chart.call_args_list:
                    call.args[0].to_json()

    # // Function Name : test_production_vertices
    # // Description   : Check plotted production optima against known solutions.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_production_vertices(self):
        """Check continuous optima in both textbook production models."""
        for tv, expected in [(False, (1500 / 3.5, 0)), (True, (80, 120))]:
            st = MagicMock()
            st.slider.return_value = 0
            VisualLabs().region(st, tv)
            trace = next(
                t
                for t in st.plotly_chart.call_args.args[0].data
                if t.name == "Continuous optimum"
            )
            np.testing.assert_allclose([trace.x[0], trace.y[0]], expected)
