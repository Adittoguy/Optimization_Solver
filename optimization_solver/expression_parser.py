"""Restricted mathematical expression parser; never evaluates user code."""

import ast
import math
import operator
import re
import sympy as sp
from .exceptions import ExpressionError, EvaluationError


class ExpressionParser:
    """Convert a restricted arithmetic grammar to SymPy expressions.

    Supports named variables, real constants and approved mathematical functions.
    Provides symbolic differentiation and finite real numerical evaluation.
    Used by numerical methods through a shared parser instance.
    """

    FUNCTIONS = {
        "sin": sp.sin,
        "cos": sp.cos,
        "tan": sp.tan,
        "atan": sp.atan,
        "exp": sp.exp,
        "log": sp.log,
        "sqrt": sp.sqrt,
        "abs": sp.Abs,
    }
    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
    }

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   parse
    # //  Description     :   Parse restricted arithmetic into a symbolic expression.
    # //  Input           :   source (str): mathematical expression.
    # //  Output          :   sympy.Expr: parsed expression.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def parse(self, source: str) -> sp.Expr:
        """Parse source (str); return a SymPy expression or raise ExpressionError."""
        if not isinstance(source, str) or len(source) > 1000:
            raise ExpressionError("Expected an expression of at most 1000 characters.")
        source = source.strip().replace("^", "**").replace("²", "**2").replace("³", "**3")
        try:
            tree = ast.parse(source, mode="eval")
            if sum(1 for _ in ast.walk(tree)) > 150:
                raise ExpressionError("Expression is too complex.")
            return self._convert(tree.body)
        except (SyntaxError, RecursionError, TypeError, OverflowError) as exc:
            raise ExpressionError("Invalid mathematical expression.") from exc

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   _convert
    # //  Description     :   Translate approved AST nodes without executing Python code.
    # //  Input           :   node (ast.AST): syntax tree node.
    # //  Output          :   sympy.Expr: symbolic value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def _convert(self, node: ast.AST) -> sp.Expr:
        """Convert node (ast.AST) recursively; return a symbolic expression."""
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            if abs(node.value) > 1e100 or not math.isfinite(node.value):
                raise ExpressionError("Numeric literal out of range.")
            return sp.sympify(node.value)
        if isinstance(node, ast.Name):
            if node.id in ("pi", "e"):
                return {"pi": sp.pi, "e": sp.E}[node.id]
            if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,31}", node.id):
                return sp.Symbol(node.id, real=True)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = self._convert(node.operand)
            return -value if isinstance(node.op, ast.USub) else value
        if isinstance(node, ast.BinOp) and type(node.op) in self.OPERATORS:
            left, right = self._convert(node.left), self._convert(node.right)
            # Avoid eager expansion of enormous numeric powers.
            if isinstance(node.op, ast.Pow):
                return sp.Pow(left, right, evaluate=False)
            return self.OPERATORS[type(node.op)](left, right)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in self.FUNCTIONS and len(node.args) == 1 and not node.keywords:
                return self.FUNCTIONS[node.func.id](self._convert(node.args[0]))
        raise ExpressionError("Unsupported mathematical syntax.")

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   derivative
    # //  Description     :   Compute symbolic derivatives.
    # //  Input           :   expression (sp.Expr), variable (sp.Symbol), order (int).
    # //  Output          :   sp.Expr: derivative.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def derivative(self, expression: sp.Expr, variable: sp.Symbol, order: int = 1) -> sp.Expr:
        """Differentiate expression by variable, order times; return sp.Expr."""
        if order not in (1, 2):
            raise ExpressionError("Only first and second derivatives are supported.")
        matches = [s for s in expression.free_symbols if s.name == variable.name]
        if len(matches) > 1:
            raise ExpressionError("Ambiguous differentiation variable.")
        if matches:
            variable = matches[0]
        return sp.diff(expression, variable, order)

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   evaluate
    # //  Description     :   Evaluate an expression at supplied coordinates.
    # //  Input           :   expression (sp.Expr), values (dict[str, float]): variable assignments.
    # //  Output          :   float: finite real objective value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def evaluate(self, expression: sp.Expr, values: dict[str, float]) -> float:
        """Evaluate expression using values; return a finite float or raise EvaluationError."""
        if any(symbol.name not in values for symbol in expression.free_symbols):
            raise EvaluationError("Missing variable assignment.")
        try:
            substitutions = {s: values[s.name] for s in expression.free_symbols}
            result = float(expression.evalf(subs=substitutions))
            # SymPy evalf may return a tiny nonzero estimate for exact cancellation.
            # Confirm exact zero only; never round a genuinely small objective to zero.
            if 0 < abs(result) < 1e-100:
                exact = expression.subs(
                    {symbol: sp.Rational(str(value)) for symbol, value in substitutions.items()}
                )
                if exact.is_zero is True:
                    result = 0.0
        except (TypeError, ValueError, OverflowError, ZeroDivisionError) as exc:
            raise EvaluationError("Expression is not finite and real at this point.") from exc
        if not math.isfinite(result):
            raise EvaluationError("Non-finite result.")
        return result
