import unittest
from optimization_solver.methods.variable_bracketing import VariableIntervalBracketing
from optimization_solver.methods.golden_section import GoldenSectionSearch
from optimization_solver.methods.interval_halving import IntervalHalving
from optimization_solver.methods.newton_raphson import NewtonRaphson
from optimization_solver.methods.bisection import Bisection
from optimization_solver.methods.secant import Secant
from optimization_solver.methods.univariate_search import UnivariateSearch
from optimization_solver.methods.hooke_jeeves import HookeJeeves


class RemainingMethodsTests(unittest.TestCase):
    """Regression tests for the eight remaining algorithms."""

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   test_variableintervalbracketing
    # //  Description     :   Verify convergence and known solution.
    # //  Input           :   None
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_variableintervalbracketing(self):
        """Verify convergence and known solution."""
        r = VariableIntervalBracketing().solve(
            expression="2-4*x+exp(x)", lower=0, upper=5, delta=0.5
        )
        self.assertTrue(r.converged, r.message)
        self.assertTrue(r.iterations)
        self.assertLessEqual(r.bracket[0], 1.386294)
        self.assertGreaterEqual(r.bracket[1], 1.386294)

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   test_goldensectionsearch
    # //  Description     :   Verify convergence and known solution.
    # //  Input           :   None
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_goldensectionsearch(self):
        """Verify convergence and known solution."""
        r = GoldenSectionSearch().solve(expression="2-4*x+exp(x)", lower=0.5, upper=2.61)
        self.assertTrue(r.converged, r.message)
        self.assertTrue(r.iterations)
        self.assertAlmostEqual(r.solution[0], 1.386294, delta=0.02)

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   test_intervalhalving
    # //  Description     :   Verify convergence and known solution.
    # //  Input           :   None
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_intervalhalving(self):
        """Verify convergence and known solution."""
        r = IntervalHalving().solve(expression="2-4*x+exp(x)", lower=0.5, upper=2.61)
        self.assertTrue(r.converged, r.message)
        self.assertTrue(r.iterations)
        self.assertAlmostEqual(r.solution[0], 1.386294, delta=0.02)

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   test_newtonraphson
    # //  Description     :   Verify convergence and known solution.
    # //  Input           :   None
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_newtonraphson(self):
        """Verify convergence and known solution."""
        r = NewtonRaphson().solve(expression="x**2+54/x", initial=1)
        self.assertTrue(r.converged, r.message)
        self.assertTrue(r.iterations)
        self.assertAlmostEqual(r.solution[0], 3, delta=0.02)

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   test_bisection
    # //  Description     :   Verify convergence and known solution.
    # //  Input           :   None
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_bisection(self):
        """Verify convergence and known solution."""
        r = Bisection().solve(expression="x**2+54/x", lower=2, upper=5)
        self.assertTrue(r.converged, r.message)
        self.assertTrue(r.iterations)
        self.assertAlmostEqual(r.solution[0], 3, delta=0.02)

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   test_secant
    # //  Description     :   Verify convergence and known solution.
    # //  Input           :   None
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_secant(self):
        """Verify convergence and known solution."""
        r = Secant().solve(expression="x**2+54/x", lower=2, upper=5)
        self.assertTrue(r.converged, r.message)
        self.assertTrue(r.iterations)
        self.assertAlmostEqual(r.solution[0], 3, delta=0.02)

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   test_univariatesearch
    # //  Description     :   Verify convergence and known solution.
    # //  Input           :   None
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_univariatesearch(self):
        """Verify convergence and known solution."""
        r = UnivariateSearch().solve(expression="(x-2)**2+(y+1)**2", initial=(0, 0))
        self.assertTrue(r.converged, r.message)
        self.assertTrue(r.iterations)
        self.assertAlmostEqual(r.solution[0], 2, delta=0.02)
        self.assertAlmostEqual(r.solution[1], -1, delta=0.02)

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   test_hookejeeves
    # //  Description     :   Verify convergence and known solution.
    # //  Input           :   None
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_hookejeeves(self):
        """Verify convergence and known solution."""
        r = HookeJeeves().solve(expression="(x-2)**2+(y+1)**2", initial=(0, 0))
        self.assertTrue(r.converged, r.message)
        self.assertTrue(r.iterations)
        self.assertAlmostEqual(r.solution[0], 2, delta=0.02)
        self.assertAlmostEqual(r.solution[1], -1, delta=0.02)

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   test_bad_bracket
    # //  Description     :   Reject a derivative interval without a minimum crossing.
    # //  Input           :   None
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_bad_bracket(self):
        """Reject a derivative interval without a minimum crossing."""
        with self.assertRaises(ValueError):
            Bisection().solve(expression="x**2", lower=1, upper=2)

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   test_newton_maximum
    # //  Description     :   Do not certify a maximum as a minimum.
    # //  Input           :   None
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_newton_maximum(self):
        """Do not certify a maximum as a minimum."""
        self.assertFalse(NewtonRaphson().solve(expression="-x**2", initial=0).converged)

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   test_budget
    # //  Description     :   Report an exhausted iteration budget.
    # //  Input           :   None
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_budget(self):
        """Report an exhausted iteration budget."""
        self.assertFalse(
            GoldenSectionSearch()
            .solve(expression="x**2", lower=-1, upper=2, max_iterations=1)
            .converged
        )
