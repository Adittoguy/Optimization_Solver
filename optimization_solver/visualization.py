"""Plot recorded optimization results without changing solver state."""

from pathlib import Path
import numpy as np
import sympy as sp
import matplotlib.pyplot as plt
from .expression_parser import ExpressionParser


class OptimizationVisualizer:
    """Create figures from an objective expression and its result history."""

    # ///////////////////////////////////////////////////////////////////////
    # // Function Name : __init__
    # // Description   : See function docstring.
    # // Input         : See function signature.
    # // Output        : See function docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # ///////////////////////////////////////////////////////////////////////
    def __init__(self, expression, result):
        """Store parsed expression, sorted variables and result."""
        self.expression = ExpressionParser().parse(expression)
        self.variables = sorted(self.expression.free_symbols, key=lambda s: s.name)
        self.result = result

    # ///////////////////////////////////////////////////////////////////////
    # // Function Name : _values
    # // Description   : See function docstring.
    # // Input         : See function signature.
    # // Output        : See function docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # ///////////////////////////////////////////////////////////////////////
    def _values(self, expression, *coords):
        """Evaluate a grid, masking nonfinite and nonreal values."""
        with np.errstate(all="ignore"):
            raw = np.asarray(
                sp.lambdify(self.variables, expression, "numpy")(*coords), dtype=complex
            )
            raw = np.broadcast_to(raw, np.broadcast(*coords).shape)
            return np.where(np.isfinite(raw) & (raw.imag == 0), raw.real, np.nan)

    # ///////////////////////////////////////////////////////////////////////
    # // Function Name : _axis
    # // Description   : See function docstring.
    # // Input         : See function signature.
    # // Output        : See function docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # ///////////////////////////////////////////////////////////////////////
    def _axis(self, bounds, samples):
        """Return a validated finite increasing sampling grid."""
        a, b = map(float, bounds)
        if not np.isfinite([a, b]).all() or a >= b or not 2 <= samples <= 1000:
            raise ValueError("Invalid bounds or sample count.")
        return np.linspace(a, b, samples)

    # ///////////////////////////////////////////////////////////////////////
    # // Function Name : objective
    # // Description   : See function docstring.
    # // Input         : See function signature.
    # // Output        : See function docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # ///////////////////////////////////////////////////////////////////////
    def objective(self, bounds, samples=400):
        """Return single-variable objective figure with recorded points and bracket."""
        if len(self.variables) != 1:
            raise ValueError("Requires one variable.")
        x = self._axis(bounds, samples)
        fig, ax = plt.subplots()
        ax.plot(x, self._values(self.expression, x), label="Objective")
        rows = self.result.iterations
        pts = [r[k] for r in rows for k in ("x", "x1", "x2", "mid") if k in r]
        if pts:
            p = np.asarray(pts, dtype=float)
            ax.scatter(p, self._values(self.expression, p), s=15, label="Recorded points")
        if rows and "lower" in rows[0] and "upper" in rows[0]:
            ax.axvspan(rows[0]["lower"], rows[0]["upper"], alpha=0.08, label="Initial interval")
        if self.result.bracket is not None:
            ax.axvspan(*self.result.bracket, alpha=0.18, label="Final bracket")
        if self.result.solution is not None and self.result.objective_value is not None:
            ax.scatter(
                self.result.solution[0],
                self.result.objective_value,
                marker="*",
                s=120,
                label="Returned point",
            )
        ax.set(xlabel=str(self.variables[0]), ylabel="f(x)", title=self.result.method)
        ax.legend()
        fig.tight_layout()
        return fig

    # ///////////////////////////////////////////////////////////////////////
    # // Function Name : convergence
    # // Description   : See function docstring.
    # // Input         : See function signature.
    # // Output        : See function docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # ///////////////////////////////////////////////////////////////////////
    def convergence(self):
        """Return history of recorded objective values or sampled best values."""
        pairs = []
        for i, r in enumerate(self.result.iterations, 1):
            vals = [
                r[k] for k in ("fx", "f1", "f2", "fm", "f_mid") if k in r and r[k] is not None
            ]
            if "next_fx" in r:
                pairs.append((r.get("iteration", i), r["next_fx"]))
            elif vals:
                pairs.append((r.get("iteration", i), min(vals)))
        if not pairs:
            raise ValueError("No objective values recorded.")
        fig, ax = plt.subplots()
        ax.plot(*zip(*pairs), marker="o")
        ax.set(
            xlabel="Iteration",
            ylabel="Recorded objective (lowest sampled if multiple)",
            title="Objective history",
        )
        fig.tight_layout()
        return fig

    # ///////////////////////////////////////////////////////////////////////
    # // Function Name : intervals
    # // Description   : See function docstring.
    # // Input         : See function signature.
    # // Output        : See function docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # ///////////////////////////////////////////////////////////////////////
    def intervals(self):
        """Return recorded lower and upper endpoints versus iteration."""
        rows = [r for r in self.result.iterations if "lower" in r and "upper" in r]
        if not rows:
            raise ValueError("No interval history recorded.")
        fig, ax = plt.subplots()
        i = [r.get("iteration", j) for j, r in enumerate(rows, 1)]
        ax.plot(i, [r["lower"] for r in rows], label="Lower")
        ax.plot(i, [r["upper"] for r in rows], label="Upper")
        ax.set(xlabel="Iteration", ylabel="Endpoint", title="Search interval history")
        ax.legend()
        fig.tight_layout()
        return fig

    # ///////////////////////////////////////////////////////////////////////
    # // Function Name : derivatives
    # // Description   : See function docstring.
    # // Input         : See function signature.
    # // Output        : See function docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # ///////////////////////////////////////////////////////////////////////
    def derivatives(self, bounds, order=1, samples=400):
        """Return a first or second derivative figure for one variable."""
        if len(self.variables) != 1 or order not in (1, 2):
            raise ValueError("Requires one variable and order 1 or 2.")
        x = self._axis(bounds, samples)
        fig, ax = plt.subplots()
        ax.plot(x, self._values(sp.diff(self.expression, self.variables[0], order), x))
        ax.axhline(0, linestyle="--")
        ax.set(xlabel=str(self.variables[0]), ylabel=f"Derivative order {order}")
        fig.tight_layout()
        return fig

    # ///////////////////////////////////////////////////////////////////////
    # // Function Name : landscape
    # // Description   : See function docstring.
    # // Input         : See function signature.
    # // Output        : See function docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # ///////////////////////////////////////////////////////////////////////
    def landscape(self, x_bounds, y_bounds, surface=False, samples=100):
        """Return a two-variable contour or surface with recorded accepted path."""
        if len(self.variables) != 2:
            raise ValueError("Requires two variables.")
        x, y = np.meshgrid(self._axis(x_bounds, samples), self._axis(y_bounds, samples))
        z = self._values(self.expression, x, y)
        if not np.isfinite(z).any():
            raise ValueError("No finite real values in grid.")
        fig = plt.figure()
        ax = fig.add_subplot(111, projection="3d" if surface else None)
        if surface:
            ax.plot_surface(x, y, z, alpha=0.65)
        else:
            fig.colorbar(ax.contourf(x, y, z, levels=20), ax=ax)
        pts = []
        for r in self.result.iterations:
            for key in ("previous", "point"):
                p = r.get(key)
                if p is not None and len(p) == 2 and (not pts or tuple(p) != pts[-1]):
                    pts.append(tuple(p))
        if pts:
            a, b = np.asarray(pts).T
            if surface:
                ax.plot(
                    a, b, self._values(self.expression, a, b), marker="o", label="Recorded path"
                )
            else:
                ax.plot(a, b, marker="o", label="Recorded path")
        if self.result.solution is not None and self.result.objective_value is not None:
            a, b = self.result.solution
            if surface:
                ax.scatter(
                    a, b, self.result.objective_value, marker="*", s=100, label="Returned point"
                )
            else:
                ax.scatter(a, b, marker="*", s=100, label="Returned point")
        ax.set(xlabel=str(self.variables[0]), ylabel=str(self.variables[1]))
        fig.tight_layout()
        return fig

    # // Function Name : save
    # // Description   : Save a PNG figure, creating parent directories; return its path.
    # // Input         : figure, path, dpi
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    @staticmethod
    # ///////////////////////////////////////////////////////////////////////
    # // Function Name : save
    # // Description   : See function docstring.
    # // Input         : See function signature.
    # // Output        : See function docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # ///////////////////////////////////////////////////////////////////////
    def save(figure, path, dpi=150):
        """Save a PNG figure, creating parent directories; return its path."""
        path = Path(path)
        if path.suffix.lower() != ".png":
            raise ValueError("Use a PNG filename.")
        from matplotlib.ticker import FuncFormatter
        from .number_formatter import format_value

        for ax in figure.axes:
            for axis in (ax.xaxis, ax.yaxis, getattr(ax, "zaxis", None)):
                if axis is not None:
                    axis.set_major_formatter(
                        FuncFormatter(lambda value, pos: format_value(value))
                    )
        path.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(path, dpi=dpi, bbox_inches="tight")
        return path
