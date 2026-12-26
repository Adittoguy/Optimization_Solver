"""Independent checks for Chapter 2 coordinate acceptance."""

import unittest
from optimization_solver.methods.univariate_search import UnivariateSearch
from optimization_solver.methods.hooke_jeeves import HookeJeeves


class DirectAcceptanceTests(unittest.TestCase):
    """Check non-increasing coordinate moves and termination."""

    # // Function Name : test_positive_tie
    # // Description   : Verify coordinate acceptance and termination.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_positive_tie(self):
        """Verify coordinate acceptance and termination."""
        for method in (UnivariateSearch, HookeJeeves):
            r = method().solve(
                expression="(x-0.5)**2", initial=0, alpha=1, delta=0.5, tolerance=1
            )
            self.assertEqual(r.solution, (1.0,))
            self.assertEqual(r.objective_value, 0.25)

    # // Function Name : test_negative_tie
    # // Description   : Verify coordinate acceptance and termination.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_negative_tie(self):
        """Verify coordinate acceptance and termination."""
        for method in (UnivariateSearch, HookeJeeves):
            r = method().solve(
                expression="(x+0.5)**2", initial=0, alpha=1, delta=0.5, tolerance=1
            )
            self.assertEqual(r.solution, (-1.0,))

    # // Function Name : test_plateau_terminates
    # // Description   : Verify coordinate acceptance and termination.
    # // Input         : self
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def test_plateau_terminates(self):
        """Verify coordinate acceptance and termination."""
        for method in (UnivariateSearch, HookeJeeves):
            r = method().solve(
                expression="x**2*(x-1)**2",
                initial=0,
                alpha=1,
                delta=0.5,
                tolerance=0.5,
                max_iterations=10,
            )
            self.assertTrue(r.converged)
            self.assertEqual(r.objective_value, 0)
