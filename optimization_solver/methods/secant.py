import math
from .base_method import BaseOptimizationMethod
from ._common import validate, interval, objective, finish, OptimizationResult, EvaluationError


class Secant(BaseOptimizationMethod):
    """Bracket a negative-to-positive derivative crossing."""

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   solve
    # //  Description     :   Find a stationary minimum using a derivative sign bracket.
    # //  Input           :   expression, lower, upper, tolerance, max_iterations
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   05/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def solve(self, *, expression, lower, upper, tolerance=0.01, max_iterations=1000):
        """Find a stationary minimum using a derivative sign bracket."""
        validate(max_iterations, *(() if tolerance is None else (tolerance,)))
        interval(lower, upper)
        p, e, s, f = objective(expression)
        d = p.derivative(e, s[0])
        dd = p.derivative(d, s[0])
        key = s[0].name
        a, b = lower, upper
        ga = p.evaluate(d, {key: a})
        gb = p.evaluate(d, {key: b})
        r = OptimizationResult("secant")
        if ga > 0 or gb < 0 or ga == gb:
            raise ValueError("Require a negative-to-positive derivative bracket.")
        if ga == 0 or gb == 0:
            x = a if ga == 0 else b
            h = p.evaluate(dd, {key: x})
            return finish(
                r,
                f,
                (x,),
                h > 0,
                (
                    "Stationary endpoint with positive curvature."
                    if h > 0
                    else "Stationary endpoint: minimum not certified by curvature."
                ),
                (a, b),
            )
        for i in range(max_iterations):
            x = a + (b - a) * (-ga / (gb - ga))
            g = p.evaluate(d, {key: x})
            r.iterations.append(
                dict(
                    iteration=i + 1,
                    lower=a,
                    upper=b,
                    x=x,
                    fx=f(x),
                    g_lower=ga,
                    g_upper=gb,
                    derivative=g,
                )
            )
            if g == 0 if tolerance is None else abs(g) <= tolerance:
                h = p.evaluate(dd, {key: x})
                return finish(
                    r,
                    f,
                    (x,),
                    h > 0,
                    (
                        (
                            "Exact stationary point; positive curvature."
                            if tolerance is None
                            else "Derivative tolerance reached; positive curvature."
                        )
                        if h > 0
                        else (
                            "Exact stationary point; optimum not certified by curvature."
                            if tolerance is None
                            else "Derivative tolerance reached; minimum not certified by curvature."
                        )
                    ),
                    (a, b),
                )
            if not a < x < b:
                break
            if g < 0:
                a, ga = x, g
            else:
                b, gb = x, g
        message = (
            f"Completed {max_iterations} requested iterations. No derivative tolerance was specified."
            if tolerance is None and len(r.iterations) == max_iterations
            else "Iteration or resolution limit."
        )
        return finish(r, f, (x,), False, message, (a, b))
