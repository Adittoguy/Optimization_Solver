"""Fixed-grid initial bracketing for single-variable minimization."""

import math
from .base_method import BaseOptimizationMethod
from ..expression_parser import ExpressionParser
from ..models import OptimizationResult


class FixedIntervalBracketing(BaseOptimizationMethod):
    """Locate the first sampled valley on a bounded uniform grid."""

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   solve
    # //  Description     :   Locate a minimum bracket using a fixed search interval.
    # //  Input           :   expression, lower, upper, delta, max_iterations.
    # //  Output          :   OptimizationResult containing bracket and evaluation history.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def solve(
        self,
        *,
        expression: str,
        lower: float,
        upper: float,
        delta: float,
        max_iterations: int = 10000,
    ) -> OptimizationResult:
        """Scan a uniform grid; return the first strict-left, non-strict-right valley."""
        if not all(math.isfinite(v) for v in (lower, upper, delta)):
            raise ValueError("Bounds and delta must be finite.")
        if lower >= upper or delta <= 0:
            raise ValueError("Require lower < upper and delta > 0.")
        if type(max_iterations) is not int or max_iterations < 3:
            raise ValueError("max_iterations must be an integer >= 3.")
        parser = ExpressionParser()
        expr = parser.parse(expression)
        if len(expr.free_symbols) != 1:
            raise ValueError("Exactly one variable is required.")
        variable = next(iter(expr.free_symbols)).name
        result = OptimizationResult(method="fixed_interval_bracketing")
        for i in range(max_iterations):
            x = lower + i * delta
            if not math.isfinite(x) or x > upper:
                break
            if result.iterations and x <= result.iterations[-1]["x"]:
                result.message = "Grid step is too small for floating-point resolution."
                return result
            fx = parser.evaluate(expr, {variable: x})
            previous = result.iterations[-1]["fx"] if result.iterations else None
            trend = (
                "initial"
                if previous is None
                else (
                    "decreasing"
                    if fx < previous
                    else "increasing" if fx > previous else "equal"
                )
            )
            result.iterations.append({"iteration": i + 1, "x": x, "fx": fx, "trend": trend})
            if len(result.iterations) >= 3:
                a, b, c = result.iterations[-3:]
                if a["fx"] > b["fx"] <= c["fx"]:
                    result.bracket = (a["x"], c["x"])
                    result.solution = (b["x"],)
                    result.objective_value = b["fx"]
                    result.converged = True
                    result.message = (
                        "Sampled minimum bracket found; solution is the middle grid point."
                    )
                    return result
        result.message = "No interior bracket found within the grid or evaluation limit."
        return result
