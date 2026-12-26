import math
from .base_method import BaseOptimizationMethod
from ._common import validate, interval, objective, finish, OptimizationResult, EvaluationError


class IntervalHalving(BaseOptimizationMethod):
    """Reduce a bounded unimodal interval without derivatives."""

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   solve
    # //  Description     :   Minimize using relative interval-width convergence.
    # //  Input           :   expression, lower, upper, tolerance, max_iterations
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def solve(self, *, expression, lower, upper, tolerance=0.001, max_iterations=1000):
        """Minimize using relative interval-width convergence."""
        validate(max_iterations, *(() if tolerance is None else (tolerance,)))
        interval(lower, upper)
        _, _, _, f = objective(expression)
        r = OptimizationResult("interval_halving")
        a, b = lower, upper
        width = b - a
        for i in range(max_iterations):
            if tolerance is not None and (b - a) / width <= tolerance:
                break
            old = (a, b)
            record = dict(iteration=i + 1, lower=a, upper=b)
            mid = a + (b - a) / 2
            x1 = a + (b - a) / 4
            x2 = b - (b - a) / 4
            f1 = f(x1)
            fm = f(mid)
            f2 = f(x2)
            if f1 < fm:
                b = mid
            elif f2 < fm:
                a = mid
            else:
                a, b = x1, x2
            record.update(x1=x1, x2=x2, mid=mid, f1=f1, f2=f2, fm=fm)
            record.update(next_lower=a, next_upper=b, relative_width=(b - a) / width)
            r.iterations.append(record)
            if old == (a, b):
                break
        ok = tolerance is not None and (b - a) / width <= tolerance
        message = (
            f"Completed {max_iterations} requested interval reductions. No tolerance was specified."
            if tolerance is None and len(r.iterations) == max_iterations
            else "Tolerance reached." if ok else "Iteration or resolution limit."
        )
        return finish(
            r,
            f,
            (a + (b - a) / 2,),
            ok,
            message,
            (a, b),
        )
