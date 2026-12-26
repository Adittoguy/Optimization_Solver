"""Shared result contract for numerical algorithms."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class OptimizationResult:
    """Store method identity, solution, convergence and iteration records.

    Attributes:
        method: Algorithm identifier.
        solution: Estimated point, or None when unavailable.
        objective_value: Objective at the estimated point.
        converged: Whether the algorithm met its stopping criterion.
        message: Explanation of termination.
        iterations: Method-specific records used by reporting modules.
        bracket: Optional retained interval.
    """

    method: str
    solution: tuple[float, ...] | None = None
    objective_value: float | None = None
    converged: bool = False
    message: str = ""
    iterations: list[dict[str, Any]] = field(default_factory=list)
    bracket: tuple[float, float] | None = None

    first_trials: list[dict[str, Any]] = field(default_factory=list)
