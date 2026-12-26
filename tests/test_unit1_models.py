"""Numerical checks for chapter-one learning models."""

import unittest
from optimization_solver.learning.labs import LearningModels


class UnitOneModelTests(unittest.TestCase):
    """Check analytic optima and combinatorial counts."""

    # // Function Name : test_models
    # // Description   : Verify textbook model calculations.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_models(self):
        """Check box, beam, tour counts and closed route length."""
        v, x = LearningModels.box(7, 5, 1)
        self.assertEqual(v, 15)
        self.assertAlmostEqual(35 - 48 * x + 12 * x * x, 0)
        self.assertEqual(LearningModels.tours(2), 1)
        self.assertEqual(LearningModels.tours(5), 12)
        self.assertEqual(LearningModels.tours(5, False), 24)
        self.assertEqual(LearningModels.route([(0, 0), (3, 0), (3, 4)], (0, 1, 2)), 12)
        self.assertAlmostEqual(LearningModels.beam(32, 8, 8)[0], 388.8)
