import unittest
import sympy as sp
from optimization_solver import ExpressionParser


class SymbolResolutionTests(unittest.TestCase):
    """Regression for symbols with differing assumptions."""

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   test_symbol_assumptions
    # //  Description     :   Resolve a same-name symbol before differentiating.
    # //  Input           :   None
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_symbol_assumptions(self):
        """Resolve a same-name symbol before differentiating."""
        p = ExpressionParser()
        e = p.parse("x**2+54/x")
        self.assertAlmostEqual(p.evaluate(p.derivative(e, sp.Symbol("x"), 2), {"x": 3}), 6)
