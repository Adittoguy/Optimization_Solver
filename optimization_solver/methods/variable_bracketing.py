import math
from .base_method import BaseOptimizationMethod
from ._common import validate, interval, objective, finish, OptimizationResult, EvaluationError


class VariableIntervalBracketing(BaseOptimizationMethod):
    """Scan a geometrically expanding grid for an interior valley."""

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   solve
    # //  Description     :   Return the first sampled bracket using geometrically growing increments.
    # //  Input           :   expression, lower, upper, delta, ratio, max_iterations
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def solve(
        self,
        *,
        expression,
        lower,
        upper,
        delta,
        ratio=(1 + math.sqrt(5)) / 2,
        max_iterations=10000,
    ):
        """Return the first sampled bracket using geometrically growing increments."""
        validate(max_iterations, delta, ratio)
        interval(lower, upper)
        if ratio <= 1:
            raise ValueError("ratio must exceed one.")
        _, _, _, f = objective(expression)
        r = OptimizationResult("variable_interval_bracketing")
        x = lower
        step = delta
        for i in range(max_iterations):
            fx = f(x)
            r.iterations.append(dict(iteration=i + 1, x=x, fx=fx, step=step))
            if len(r.iterations) >= 3:
                a, b, c = r.iterations[-3:]
                if a["fx"] > b["fx"] <= c["fx"]:
                    return finish(
                        r, f, (b["x"],), True, "Sampled bracket found.", (a["x"], c["x"])
                    )
            nxt = x + step
            if not math.isfinite(nxt) or nxt > upper or nxt <= x:
                break
            x = nxt
            step *= ratio
        r.message = "No interior bracket found."
        return r
