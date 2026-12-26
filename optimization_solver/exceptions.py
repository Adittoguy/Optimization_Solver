"""Domain-specific errors."""


class ExpressionError(ValueError):
    """Raised when an expression is unsupported or invalid."""


class EvaluationError(ValueError):
    """Raised when evaluation does not yield a finite real number."""
