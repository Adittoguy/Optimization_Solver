"""Independent analytical and SciPy numerical regression checks."""

import unittest
import math
from scipy.optimize import minimize_scalar, minimize
from optimization_solver.engine import OptimizationEngine, REGISTRY
from optimization_solver.exceptions import EvaluationError


class NumericalValidation(unittest.TestCase):
    """Check accuracy, failure modes and known local-search limitations."""

    # //////////////////////////////////////////////////////////////
    # // Function Name : test_textbook_brackets
    # // Description   : Numerical regression check.
    # // Input         : Test fixture (self).
    # // Output        : None; assertions validate behavior.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def test_textbook_brackets(self):
        """Textbook brackets."""
        for name in ("fixed_bracketing", "variable_bracketing"):
            with self.subTest(method=name):
                r = REGISTRY[name]().solve(
                    expression="2-4*x+exp(x)", lower=0, upper=2.7, delta=0.5
                )
                self.assertTrue(r.converged)
                self.assertLessEqual(r.bracket[0], math.log(4))
                self.assertGreaterEqual(r.bracket[1], math.log(4))

    # //////////////////////////////////////////////////////////////
    # // Function Name : test_bounded_reference
    # // Description   : Numerical regression check.
    # // Input         : Test fixture (self).
    # // Output        : None; assertions validate behavior.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def test_bounded_reference(self):
        """Bounded reference."""
        ref = minimize_scalar(
            lambda x: 2 - 4 * x + math.exp(x), bounds=(0.5, 2.61), method="bounded"
        )
        self.assertTrue(ref.success)
        for name in ("golden_section", "interval_halving"):
            with self.subTest(method=name):
                r = REGISTRY[name]().solve(
                    expression="2-4*x+exp(x)", lower=0.5, upper=2.61, tolerance=1e-5
                )
                self.assertTrue(r.converged)
                self.assertAlmostEqual(r.solution[0], ref.x, delta=3e-5)
                self.assertAlmostEqual(r.objective_value, ref.fun, delta=1e-8)

    # //////////////////////////////////////////////////////////////
    # // Function Name : test_derivative_reference
    # // Description   : Numerical regression check.
    # // Input         : Test fixture (self).
    # // Output        : None; assertions validate behavior.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def test_derivative_reference(self):
        """Derivative reference."""
        for name in ("newton_raphson", "bisection", "secant"):
            with self.subTest(method=name):
                params = (
                    {"initial": 1} if name == "newton_raphson" else {"lower": 2, "upper": 5}
                )
                r = REGISTRY[name]().solve(expression="x**2+54/x", tolerance=1e-6, **params)
                self.assertTrue(r.converged)
                self.assertAlmostEqual(r.solution[0], 3, delta=1e-5)
                self.assertAlmostEqual(r.objective_value, 27, delta=1e-8)

    # //////////////////////////////////////////////////////////////
    # // Function Name : test_direct_reference
    # // Description   : Numerical regression check.
    # // Input         : Test fixture (self).
    # // Output        : None; assertions validate behavior.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def test_direct_reference(self):
        """Direct reference."""
        ref = minimize(lambda p: (p[0] - 2) ** 2 + (p[1] + 1) ** 2, [0, 0])
        self.assertTrue(ref.success)
        for name in ("univariate_search", "hooke_jeeves"):
            with self.subTest(method=name):
                r = REGISTRY[name]().solve(
                    expression="(x-2)**2+(y+1)**2",
                    initial=(0, 0),
                    alpha=0.5,
                    delta=0.1,
                    tolerance=0.01,
                )
                self.assertTrue(r.converged)
                self.assertAlmostEqual(r.solution[0], ref.x[0], delta=0.02)
                self.assertAlmostEqual(r.solution[1], ref.x[1], delta=0.02)

    # //////////////////////////////////////////////////////////////
    # // Function Name : test_maximization_all
    # // Description   : Numerical regression check.
    # // Input         : Test fixture (self).
    # // Output        : None; assertions validate behavior.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def test_maximization_all(self):
        """Maximization all."""
        for method in ("golden section", "interval halving", "bisection", "secant"):
            with self.subTest(method=method):
                r = (
                    OptimizationEngine()
                    .solve(
                        f"Maximize f(t) = 3+14*t-5*t**2 over [0,5] using {method} with tolerance 0.0001"
                    )
                    .result
                )
                self.assertTrue(r.converged)
                self.assertAlmostEqual(r.solution[0], 1.4, delta=0.001)
                self.assertAlmostEqual(r.objective_value, 12.8, delta=1e-5)

    # //////////////////////////////////////////////////////////////
    # // Function Name : test_invalid_domain
    # // Description   : Numerical regression check.
    # // Input         : Test fixture (self).
    # // Output        : None; assertions validate behavior.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def test_invalid_domain(self):
        """Invalid domain."""
        with self.assertRaises(EvaluationError):
            REGISTRY["newton_raphson"]().solve(expression="x**2+54/x", initial=0)
        with self.assertRaises(EvaluationError):
            REGISTRY["golden_section"]().solve(expression="log(x)", lower=-5, upper=-1)

    # //////////////////////////////////////////////////////////////
    # // Function Name : test_invalid_controls
    # // Description   : Numerical regression check.
    # // Input         : Test fixture (self).
    # // Output        : None; assertions validate behavior.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def test_invalid_controls(self):
        """Invalid controls."""
        for params in (
            {"lower": 5, "upper": 0},
            {"lower": 0, "upper": 5, "tolerance": 0},
            {"lower": 0, "upper": 5, "max_iterations": 0},
        ):
            with self.subTest(params=params), self.assertRaises(ValueError):
                REGISTRY["golden_section"]().solve(expression="x**2", **params)

    # //////////////////////////////////////////////////////////////
    # // Function Name : test_iteration_limit
    # // Description   : Numerical regression check.
    # // Input         : Test fixture (self).
    # // Output        : None; assertions validate behavior.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def test_iteration_limit(self):
        """Iteration limit."""
        r = REGISTRY["golden_section"]().solve(
            expression="(x-2)**2", lower=0, upper=5, tolerance=1e-9, max_iterations=1
        )
        self.assertFalse(r.converged)
        self.assertEqual(len(r.iterations), 1)

    # //////////////////////////////////////////////////////////////
    # // Function Name : test_boundary
    # // Description   : Numerical regression check.
    # // Input         : Test fixture (self).
    # // Output        : None; assertions validate behavior.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def test_boundary(self):
        """Boundary."""
        r = REGISTRY["golden_section"]().solve(expression="x", lower=0, upper=5, tolerance=1e-5)
        self.assertTrue(r.converged)
        self.assertAlmostEqual(r.solution[0], 0, delta=5e-5)

    # //////////////////////////////////////////////////////////////
    # // Function Name : test_nonconvex_local
    # // Description   : Numerical regression check.
    # // Input         : Test fixture (self).
    # // Output        : None; assertions validate behavior.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def test_nonconvex_local(self):
        """Nonconvex local."""
        for initial, target in ((-2, -1), (2, 1)):
            r = REGISTRY["newton_raphson"]().solve(
                expression="(x**2-1)**2", initial=initial, tolerance=1e-7
            )
            self.assertTrue(r.converged)
            self.assertAlmostEqual(r.solution[0], target, delta=1e-5)

    # //////////////////////////////////////////////////////////////
    # // Function Name : test_flat_minimum_not_certified
    # // Description   : Numerical regression check.
    # // Input         : Test fixture (self).
    # // Output        : None; assertions validate behavior.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def test_flat_minimum_not_certified(self):
        """Flat minimum not certified."""
        r = REGISTRY["newton_raphson"]().solve(expression="x**4", initial=0)
        self.assertFalse(r.converged)

    # //////////////////////////////////////////////////////////////
    # // Function Name : test_monotonic_no_bracket
    # // Description   : Numerical regression check.
    # // Input         : Test fixture (self).
    # // Output        : None; assertions validate behavior.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def test_monotonic_no_bracket(self):
        """Monotonic no bracket."""
        for name in ("fixed_bracketing", "variable_bracketing"):
            r = REGISTRY[name]().solve(expression="x", lower=0, upper=5, delta=0.5)
            self.assertFalse(r.converged)
            self.assertIsNone(r.bracket)
