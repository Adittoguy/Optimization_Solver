import math
from .base_method import BaseOptimizationMethod
from ._common import validate, interval, objective, finish, OptimizationResult, EvaluationError


class NewtonRaphson(BaseOptimizationMethod):
    """Find a stationary minimum using symbolic first and second derivatives."""

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   solve
    # //  Description     :   Iterate Newton steps; require positive curvature at convergence.
    # //  Input           :   expression, initial, tolerance, max_iterations
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def solve(self, *, expression, initial, tolerance=0.01, max_iterations=1000):
        """Iterate Newton steps; require positive curvature at convergence."""
        validate(max_iterations, tolerance)
        if not math.isfinite(initial):
            raise ValueError("Initial point must be finite.")
        p, e, s, f = objective(expression)
        d = p.derivative(e, s[0])
        dd = p.derivative(e, s[0], 2)
        x = initial
        r = OptimizationResult("newton_raphson")
        for i in range(max_iterations):
            g = p.evaluate(d, {s[0].name: x})
            h = p.evaluate(dd, {s[0].name: x})
            fx = f(x)
            r.iterations.append(
                dict(iteration=i + 1, x=x, fx=fx, first_derivative=g, second_derivative=h)
            )
            if abs(g) <= tolerance:
                return finish(
                    r,
                    f,
                    (x,),
                    h > 0,
                    (
                        "Stationary point with positive curvature."
                        if h > 0
                        else "Minimum not certified by curvature."
                    ),
                )
            if h == 0:
                return finish(r, f, (x,), False, "Zero curvature.")
            nxt = x - g / h
            if not math.isfinite(nxt) or nxt == x:
                break
            if i + 1 < max_iterations:
                x = nxt
        return finish(r, f, (x,), False, "Iteration or resolution limit.")
