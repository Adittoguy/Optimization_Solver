import math
from .base_method import BaseOptimizationMethod
from ._common import validate, interval, objective, finish, OptimizationResult, EvaluationError


# /////////////////////////////////////////////////////////////////////////////////////////////////
# //
# //  Function Name   :   direct_search
# //  Description     :   Run coordinate exploration with optional pattern moves and additive step reduction.
# //  Input           :   method, expression, initial, alpha, delta, tolerance, max_iterations, pattern
# //  Output          :   See function docstring and return value.
# //  Author          :   Aditya Bhaskar Sanap
# //  Date            :   05/12/2026
# //
# /////////////////////////////////////////////////////////////////////////////////////////////////
def direct_search(
    method, expression, initial, alpha, delta, tolerance, max_iterations, pattern
):
    """Run coordinate exploration with optional pattern moves and additive step reduction."""
    validate(max_iterations, alpha, delta, tolerance)
    _, _, symbols, f = objective(expression, False)
    x = (
        tuple(initial[s.name] for s in symbols)
        if isinstance(initial, dict)
        else (float(initial),) if isinstance(initial, (int, float)) else tuple(initial)
    )
    if len(x) != len(symbols) or not all(map(math.isfinite, x)):
        raise ValueError("Initial coordinates must match sorted variable names.")
    r = OptimizationResult(method)
    fx = f(*x)

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   trial
    # //  Description     :   Reject invalid-domain trial points without losing the current feasible point.
    # //  Input           :   point
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   05/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def trial(point):
        """Reject invalid-domain trial points without losing the current feasible point."""
        try:
            return f(*point)
        except EvaluationError:
            return math.inf

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   explore
    # //  Description     :   Try positive then negative coordinate moves; retain non-increasing moves.
    # //  Input           :   point, value, step
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   05/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def explore(point, value, step, stage):
        """Try positive then negative coordinate moves; retain non-increasing moves."""
        for j in range(len(point)):
            for sign in (1, -1):
                candidate = list(point)
                candidate[j] += sign * step
                candidate = tuple(candidate)
                v = trial(candidate)
                accepted = v <= value
                if i == 0:
                    r.first_trials.append(
                        {
                            "Stage": stage,
                            "Coordinate": symbols[j].name,
                            "Trial": candidate,
                            "Objective": v,
                            "Previous objective": value,
                            "Accepted": accepted,
                        }
                    )
                if accepted:
                    point, value = candidate, v
                    break
        return point, value

    for i in range(max_iterations):
        old = x
        oldfx = fx
        x, fx = explore(x, fx, alpha, "Coordinate exploration")
        pattern_point = None
        if pattern and fx < oldfx:
            pattern_point = tuple(2 * v - u for u, v in zip(old, x))
            pv = trial(pattern_point)
            if i == 0:
                r.first_trials.append(
                    {
                        "Stage": "Pattern extrapolation",
                        "Coordinate": "All",
                        "Trial": pattern_point,
                        "Objective": pv,
                        "Previous objective": fx,
                        "Accepted": "Explore" if math.isfinite(pv) else "Invalid",
                    }
                )
            if math.isfinite(pv):
                candidate, cv = explore(pattern_point, pv, alpha, "Pattern exploration")
                if cv < fx:
                    x, fx = candidate, cv
        r.iterations.append(
            dict(
                iteration=i + 1,
                alpha=alpha,
                previous=old,
                point=x,
                fx=fx,
                pattern_point=pattern_point,
            )
        )
        if fx < oldfx:
            continue
        if alpha <= tolerance:
            return finish(
                r,
                f,
                x,
                True,
                "Step-size stopping criterion reached; global optimality is not certified.",
            )
        alpha = max(tolerance, alpha - delta)
    return finish(r, f, x, False, "Iteration limit.")
