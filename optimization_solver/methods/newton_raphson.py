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
        validate(max_iterations, *(() if tolerance is None else (tolerance,)))
        if not math.isfinite(initial):
            raise ValueError("Initial point must be finite.")
        p, e, s, f = objective(expression)
        d = p.derivative(e, s[0])
        dd = p.derivative(e, s[0], 2)
        x = initial
        r = OptimizationResult("newton_raphson")
        return self._fixed_updates(p, s[0].name, f, d, dd, x, max_iterations, r, tolerance)

    # // Function Name : _fixed_updates
    # // Description   : Perform actual Newton updates, checking the supplied stopping criterion.
    # // Input         : parser, variable, objective, first, second, initial, count, result
    # // Output        : OptimizationResult with before/after values for each real update
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 27/12/2026
    @staticmethod
    def _fixed_updates(
        parser, variable, objective, first, second, initial, count, result, tolerance=None
    ):
        """Count updates, not evaluations; retain an explicit local approximation."""
        x = initial
        for i in range(count):
            g = parser.evaluate(first, {variable: x})
            h = parser.evaluate(second, {variable: x})
            if g == 0 if tolerance is None else abs(g) <= tolerance:
                return finish(
                    result,
                    objective,
                    (x,),
                    h > 0,
                    (
                        (
                            "Exact stationary point reached before further updates."
                            if tolerance is None
                            else "Derivative tolerance reached; positive curvature."
                        )
                        if h > 0
                        else "Stationary point; optimum not certified by curvature."
                    ),
                )
            if h == 0:
                return finish(
                    result,
                    objective,
                    (x,),
                    False,
                    "Zero curvature; Newton update is undefined.",
                )
            nxt = x - g / h
            if not math.isfinite(nxt) or nxt == x:
                return finish(
                    result,
                    objective,
                    (x,),
                    False,
                    "Newton update exceeded numerical resolution.",
                )
            fx = objective(x)
            try:
                next_fx = objective(nxt)
                # A completed update must also have finite derivatives at its destination.
                parser.evaluate(first, {variable: nxt})
                parser.evaluate(second, {variable: nxt})
            except (EvaluationError, ValueError, ArithmeticError):
                return finish(
                    result,
                    objective,
                    (x,),
                    False,
                    "Newton update left the valid differentiable domain.",
                )
            result.iterations.append(
                dict(
                    iteration=i + 1,
                    x=x,
                    fx=fx,
                    first_derivative=g,
                    second_derivative=h,
                    next_x=nxt,
                    next_fx=next_fx,
                )
            )
            x = nxt
        gradient = parser.evaluate(first, {variable: x})
        curvature = parser.evaluate(second, {variable: x})
        if tolerance is not None:
            meets = abs(gradient) <= tolerance
            return finish(
                result,
                objective,
                (x,),
                meets and curvature > 0,
                (
                    (
                        "Derivative tolerance reached; positive curvature."
                        if curvature > 0
                        else "Derivative tolerance reached; optimum not certified by curvature."
                    )
                    if meets
                    else "Iteration limit reached."
                ),
            )
        status = (
            "positive effective curvature"
            if curvature > 0
            else "optimum not certified by curvature"
        )
        return finish(
            result,
            objective,
            (x,),
            gradient == 0 and curvature > 0,
            f"Completed {count} requested Newton updates. Final |f′| = {abs(gradient):.6g}; "
            f"{status}. No tolerance was specified; this is a local estimate.",
        )
