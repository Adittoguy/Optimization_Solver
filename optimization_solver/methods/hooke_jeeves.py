import math
from .base_method import BaseOptimizationMethod
from ._common import validate, interval, objective, finish, OptimizationResult, EvaluationError
from ._direct import direct_search


class HookeJeeves(BaseOptimizationMethod):
    """Perform derivative-free coordinate search with pattern extrapolation."""

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   solve
    # //  Description     :   Return an approximate local minimum and sweep history.
    # //  Input           :   expression, initial, alpha, delta, tolerance, max_iterations
    # //  Output          :   See function docstring and return value.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    def solve(
        self, *, expression, initial, alpha=0.5, delta=0.1, tolerance=0.01, max_iterations=1000
    ):
        """Return an approximate local minimum and sweep history."""
        return direct_search(
            "hooke_jeeves", expression, initial, alpha, delta, tolerance, max_iterations, True
        )
