"""Human-readable stopping criteria from the actual implemented method contracts."""

from .analyzer import BUDGET_METHODS


class StoppingCriteria:
    """Describe what a reported iteration count and successful stop really mean."""

    # // Function Name : scalar
    # // Description   : Report the criterion and iteration budget without inventing tolerance.
    # // Author        : Aditya Bhaskar Sanap
    @staticmethod
    def scalar(method, parameters):
        tolerance = parameters.get("tolerance")
        count = parameters.get("max_iterations")
        if method in ("fixed_bracketing", "variable_bracketing"):
            criterion = "Three adjacent samples bracket a valley in the effective objective"
            if count is not None:
                criterion += f"; at most {count} samples"
            return criterion + "; not a final optimum test"
        if method in BUDGET_METHODS and tolerance is None:
            if count is None:
                return "A tolerance or iteration count is required"
            if method in ("golden_section", "interval_halving"):
                return (
                    f"{count} requested interval reductions (may stop at numerical resolution)"
                )
            return f"{count} requested iterations; exact stationarity or numerical limits can stop early"
        if tolerance is None:
            return "Step-size tolerance required"
        eps = f"{tolerance:.6g}"
        if method in ("golden_section", "interval_halving"):
            criterion = f"Relative interval width (b−a)/(b₀−a₀) ≤ {eps}"
        elif method in ("newton_raphson", "bisection", "secant"):
            criterion = f"|f′(x)| ≤ {eps}; suitable curvature required"
        else:
            criterion = f"Step size α ≤ {eps} with no strict improvement"
        if count is not None:
            criterion += f"; at most {count} iterations"
        return criterion

    # // Function Name : gradient
    # // Description   : Explain gradient norm and requested update count.
    # // Author        : Aditya Bhaskar Sanap
    @staticmethod
    def gradient(request):
        eps = request["epsilon"]
        count = request["limit"]
        if eps is None:
            return f"{count} requested updates; exact stationarity or line-search failure may stop early"
        return f"Gradient length ≤ {eps:.6g}; at most {count} updates; not global certification"

    # // Function Name : constrained
    # // Description   : Distinguish LP tableau termination from graphical candidate evaluation.
    # // Author        : Aditya Bhaskar Sanap
    @staticmethod
    def constrained(method, linear=True):
        if method == "Simplex":
            return "Feasible Phase I basis; no improving reduced cost (tolerance 1e-9), or exceptional status"
        if linear:
            return "Feasible candidate evaluation and LP feasibility/optimality checks; no iterative tolerance"
        return (
            "Feasible boundary/interior candidate evaluation; global optimum may be unverified"
        )
