"""Independent checks of Chapter 1 numerical and graph claims."""

import unittest
import math
from unittest.mock import MagicMock
import numpy as np
from optimization_solver.learning.labs import LearningModels, VisualLabs
from optimization_solver.learning.unit1 import UnitOneLab


class UnitOneAccuracyAudit(unittest.TestCase):
    """Validate source examples and the actual rendered objective surface."""

    # // Function Name : test_cylinder
    # // Description   : Check infeasibility and plotted objective.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_cylinder(self):
        """Verify both surfaces against the exercise formulation."""
        st = MagicMock()
        st.radio.return_value = "Choose"
        st.selectbox.return_value = "1.5 Cylinder"
        st.slider.side_effect = lambda label, lo, hi, value, **kw: value
        UnitOneLab().practice(st, VisualLabs())
        figures = {c.kwargs["key"]: c.args[0] for c in st.plotly_chart.call_args_list}
        v = figures["u1_cylinder"].data[0]
        a = figures["u1_cylinder_area"].data[0]
        self.assertAlmostEqual(np.max(v.z), 125 * math.pi)
        self.assertLess(np.max(v.z), 500)
        np.testing.assert_allclose(
            a.z, 2 * math.pi * np.asarray(a.x) * (np.asarray(a.x) + np.asarray(a.y))
        )

    # // Function Name : test_source_values
    # // Description   : Check beam residuals and tour counts independently.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_source_values(self):
        """Verify representative exact values from the source models."""
        np.testing.assert_allclose(LearningModels.beam(32, 8, 8), (388.8, 0, -17))
        self.assertEqual(LearningModels.tours(5), 12)
        self.assertEqual(LearningModels.tours(5, False), 24)
        self.assertAlmostEqual(LearningModels.tours(50) / 1e62, 3.0414093201713376)
