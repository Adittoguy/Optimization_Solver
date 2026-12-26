"""Core parser regression tests."""

import unittest
import sympy as sp
from optimization_solver import ExpressionParser
from optimization_solver.exceptions import ExpressionError, EvaluationError


class ParserTests(unittest.TestCase):
    """Verify parsing, derivatives, numerical evaluation and rejected syntax."""

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   test_derivatives
    # //  Description     :   Verify derivatives.
    # //  Input           :   No input parameters.
    # //  Output          :   None.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_derivatives(self) -> None:
        """Verify derivatives; return None."""
        parser = ExpressionParser()
        f = parser.parse("x^2 + 54/x")
        x = next(iter(f.free_symbols))
        self.assertAlmostEqual(parser.evaluate(parser.derivative(f, x), {"x": 3}), 0)
        self.assertAlmostEqual(parser.evaluate(f, {"x": 3}), 27)

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   test_reject_code
    # //  Description     :   Verify reject code.
    # //  Input           :   No input parameters.
    # //  Output          :   None.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_reject_code(self) -> None:
        """Verify reject code; return None."""
        with self.assertRaises(ExpressionError):
            ExpressionParser().parse('__import__("os")')

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   test_domain
    # //  Description     :   Verify domain.
    # //  Input           :   No input parameters.
    # //  Output          :   None.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def test_domain(self) -> None:
        """Verify domain; return None."""
        parser = ExpressionParser()
        with self.assertRaises(EvaluationError):
            parser.evaluate(parser.parse("1/x"), {"x": 0})
