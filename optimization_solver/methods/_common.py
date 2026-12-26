import math
from ..expression_parser import ExpressionParser
from ..models import OptimizationResult
from ..exceptions import EvaluationError


# /////////////////////////////////////////////////////////////////////////////////////////////////
# //
# //  Function Name   :   validate
# //  Description     :   Validate iteration budget and positive numerical controls.
# //  Input           :   max_iterations, *positive
# //  Output          :   See function docstring and return value.
# //  Author          :   Aditya Bhaskar Sanap
# //  Date            :   01/12/2026
# //
# /////////////////////////////////////////////////////////////////////////////////////////////////
def validate(max_iterations, *positive):
    """Validate iteration budget and positive numerical controls."""
    if (
        type(max_iterations) is not int
        or max_iterations < 1
        or any(not math.isfinite(v) or v <= 0 for v in positive)
    ):
        raise ValueError(
            "Require positive finite controls and positive integer iteration limit."
        )


# /////////////////////////////////////////////////////////////////////////////////////////////////
# //
# //  Function Name   :   interval
# //  Description     :   Validate finite ordered bounds.
# //  Input           :   lower, upper
# //  Output          :   See function docstring and return value.
# //  Author          :   Aditya Bhaskar Sanap
# //  Date            :   01/12/2026
# //
# /////////////////////////////////////////////////////////////////////////////////////////////////
def interval(lower, upper):
    """Validate finite ordered bounds."""
    if not all(map(math.isfinite, (lower, upper, upper - lower))) or lower >= upper:
        raise ValueError("Require finite lower < upper.")


# /////////////////////////////////////////////////////////////////////////////////////////////////
# //
# //  Function Name   :   objective
# //  Description     :   Return parser, expression, ordered symbols and numerical objective.
# //  Input           :   expression, single
# //  Output          :   See function docstring and return value.
# //  Author          :   Aditya Bhaskar Sanap
# //  Date            :   01/12/2026
# //
# /////////////////////////////////////////////////////////////////////////////////////////////////
def objective(expression, single=True):
    """Return parser, expression, ordered symbols and numerical objective."""
    p = ExpressionParser()
    e = p.parse(expression)
    symbols = sorted(e.free_symbols, key=lambda s: s.name)
    if not symbols or (single and len(symbols) != 1):
        raise ValueError("Invalid number of variables.")

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   evaluate
    # //  Description     :   Evaluate at coordinates in symbol-name order.
    # //  Input           :   , *point
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def evaluate(*point):
        """Evaluate at coordinates in symbol-name order."""
        return p.evaluate(e, dict(zip((s.name for s in symbols), point)))

    return p, e, symbols, evaluate


# /////////////////////////////////////////////////////////////////////////////////////////////////
# //
# //  Function Name   :   finish
# //  Description     :   Populate the shared result contract.
# //  Input           :   r, f, point, ok, message, bracket
# //  Output          :   See function docstring and return value.
# //  Author          :   Aditya Bhaskar Sanap
# //  Date            :   01/12/2026
# //
# /////////////////////////////////////////////////////////////////////////////////////////////////
def finish(r, f, point, ok, message, bracket=None):
    """Populate the shared result contract."""
    r.solution = tuple(point)
    r.objective_value = f(*point)
    r.converged = ok
    r.message = message
    r.bracket = bracket
    return r
