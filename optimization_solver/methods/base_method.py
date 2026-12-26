"""Abstract contract shared by optimization algorithms."""

from abc import ABC, abstractmethod
from ..models import OptimizationResult


class BaseOptimizationMethod(ABC):
    """Define the common solver interface for concrete numerical algorithms."""

    # /////////////////////////////////////////////////////////////////////////////////////////////////
    # //
    # //  Function Name   :   solve
    # //  Description     :   Execute a concrete optimization algorithm.
    # //  Input           :   **parameters: method-specific keyword arguments.
    # //  Output          :   OptimizationResult: numerical result and history.
    # //  Author          :   Aditya Bhaskar Sanap
    # //  Date            :   01/12/2026
    # //
    # /////////////////////////////////////////////////////////////////////////////////////////////////
    @abstractmethod
    def solve(self, **parameters) -> OptimizationResult:
        """Solve using method-specific parameters; return OptimizationResult."""
        raise NotImplementedError
