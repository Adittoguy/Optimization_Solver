"""Independent reference checks for Chapters 1 and 2."""

import math
import unittest
from scipy.optimize import minimize_scalar
from optimization_solver.engine import OptimizationEngine, REGISTRY
from optimization_solver.learning.unit2 import UnitTwoLab
from optimization_solver.learning.labs import LearningModels


class AccuracyAudit(unittest.TestCase):
    """Check reference exercises and stationary-point failure cases."""

    # // Function Name : test_stationary_maximum
    # // Description   : Reject false minimum certification at stationary maxima.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_stationary_maximum(self):
        """Check endpoint maxima and valid endpoint minima."""
        for name in ("bisection", "secant"):
            with self.subTest(method=name):
                method = REGISTRY[name]()
                self.assertFalse(
                    method.solve(expression="x**3-x**2", lower=0, upper=2).converged
                )
                self.assertTrue(method.solve(expression="x**2", lower=0, upper=2).converged)
                self.assertFalse(method.solve(expression="x**4", lower=0, upper=2).converged)
                self.assertFalse(
                    method.solve(expression="x**4-x**2", lower=-2, upper=2).converged
                )

    # // Function Name : test_reference_exercises
    # // Description   : Compare numerical exercises against independent optima.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_reference_exercises(self):
        """Verify all eleven numerical exercise entries."""
        box = (30 - math.sqrt(300)) / 6
        ref = minimize_scalar(
            lambda x: 0.65 - 0.75 / (1 + x * x) - 0.65 * x * math.atan(1 / x),
            bounds=(1e-6, 3),
            method="bounded",
        )
        expected = [box, box, box, ref.x, math.pi / 3, math.pi / 3, 6, math.e, 1.4, 1.4, 1.4]
        tolerances = [None, 0.025, 0.005, 0.075, 0.008, 0.008, 0.01, 0.04, 0.002, 0.002, 0.015]
        for (name, (question, _)), target, tol in zip(
            UnitTwoLab.EXERCISES.items(), expected, tolerances
        ):
            with self.subTest(exercise=name):
                r = OptimizationEngine().solve(question).result
                self.assertTrue(r.converged)
                if tol is None:
                    self.assertLessEqual(r.bracket[0], target)
                    self.assertGreaterEqual(r.bracket[1], target)
                else:
                    self.assertAlmostEqual(r.solution[0], target, delta=tol)

    # // Function Name : test_box_and_tours
    # // Description   : Verify analytic box cut and directed tour counts.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_box_and_tours(self):
        """Check Chapter 1 model and exercises 1.3 and 1.15."""
        for w, b in ((7, 5), (20, 10), (5, 5)):
            _, cut = LearningModels.box(w, b, 1)
            self.assertAlmostEqual(w * b - 4 * (w + b) * cut + 12 * cut * cut, 0)
            self.assertGreater(LearningModels.box(w, b, cut)[0], 0)
        for n in (3, 4, 5, 50, 55, 100):
            self.assertEqual(LearningModels.tours(n, False), math.factorial(n - 1))
            self.assertEqual(LearningModels.tours(n), math.factorial(n - 1) // 2)
