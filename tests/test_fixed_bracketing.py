"""Regression tests for fixed interval bracketing."""

import unittest
from optimization_solver.methods.fixed_bracketing import FixedIntervalBracketing


class TestFixedBracketing(unittest.TestCase):
    """Verify successful bracketing, failure reporting and validation."""

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # // Function Name   : test_textbook
    # // Description     : Verify the textbook bracket.
    # // Input           : None.
    # // Output          : None; assertions verify behavior.
    # // Author          : Aditya Bhaskar Sanap
    # // Date            : 01/12/2026
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_textbook(self):
        """Verify the textbook bracket."""
        result = FixedIntervalBracketing().solve(
            expression="2-4*x+exp(x)", lower=0, upper=2.7, delta=0.5
        )
        self.assertTrue(result.converged)
        self.assertEqual(result.bracket, (1.0, 2.0))
        self.assertEqual(len(result.iterations), 5)

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # // Function Name   : test_monotonic
    # // Description     : Verify no interior bracket for a monotonic function.
    # // Input           : None.
    # // Output          : None; assertions verify behavior.
    # // Author          : Aditya Bhaskar Sanap
    # // Date            : 01/12/2026
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_monotonic(self):
        """Verify no interior bracket for a monotonic function."""
        result = FixedIntervalBracketing().solve(expression="x", lower=0, upper=3, delta=0.5)
        self.assertFalse(result.converged)
        self.assertIsNone(result.bracket)

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # // Function Name   : test_invalid_delta
    # // Description     : Reject a nonpositive step.
    # // Input           : None.
    # // Output          : None; assertions verify behavior.
    # // Author          : Aditya Bhaskar Sanap
    # // Date            : 01/12/2026
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_invalid_delta(self):
        """Reject a nonpositive step."""
        with self.assertRaises(ValueError):
            FixedIntervalBracketing().solve(expression="x**2", lower=0, upper=3, delta=0)

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # // Function Name   : test_limit
    # // Description     : Verify the evaluation limit.
    # // Input           : None.
    # // Output          : None; assertions verify behavior.
    # // Author          : Aditya Bhaskar Sanap
    # // Date            : 01/12/2026
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_limit(self):
        """Verify the evaluation limit."""
        result = FixedIntervalBracketing().solve(
            expression="(x-5)**2", lower=0, upper=10, delta=1, max_iterations=3
        )
        self.assertFalse(result.converged)
        self.assertEqual(len(result.iterations), 3)
