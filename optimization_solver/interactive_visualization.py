"""Interactive views of recorded solver history; no optimization is performed here."""

import numpy as np
import sympy as sp
import plotly.graph_objects as go
from .visualization import OptimizationVisualizer


class InteractiveVisualizer(OptimizationVisualizer):
    """Render actual recorded iterations in Plotly, using the original objective."""

    # //////////////////////////////////////////////////////////////
    # // Function Name : __init__
    # // Description   : See docstring.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def __init__(self, run):
        """Initialize from an engine result."""
        super().__init__(run.analysis.expression, run.result)
        self.run = run

    # //////////////////////////////////////////////////////////////
    # // Function Name : bounds
    # // Description   : See docstring.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def bounds(self, values):
        """Return a padded finite plotting range."""
        if self.run.analysis.domain:
            return self.run.analysis.parameters["lower"], self.run.analysis.parameters["upper"]
        a, b = min(values), max(values)
        pad = max((b - a) * 0.15, 0.1)
        return a - pad, b + pad

    # //////////////////////////////////////////////////////////////
    # // Function Name : figure
    # // Description   : See docstring.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def figure(self, step, surface=False, objective_view=False):
        """Show recorded history through a selected row, with current samples highlighted."""
        rows = self.result.iterations
        if not 1 <= step <= len(rows):
            raise ValueError("Invalid history row")
        row = rows[step - 1]
        fig = go.Figure()
        if len(self.variables) == 1:
            keys = ("x", "next_x", "x1", "x2", "mid")
            pts = [float(r[k]) for r in rows for k in keys if k in r]
            endpoints = [float(r[k]) for r in rows for k in ("lower", "upper") if k in r]
            final = list(self.result.solution or ())
            if not pts:
                raise ValueError("No recorded scalar points")
            x = self._axis(self.bounds(pts + endpoints + final), 500)
            derivative = self.result.method.lower().replace("–", "-")
            is_derivative = not objective_view and any(
                k in row for k in ("first_derivative", "derivative")
            )
            expr = (
                sp.diff(self.expression, self.variables[0])
                if is_derivative
                else self.expression
            )
            fig.add_trace(
                go.Scatter(
                    x=x,
                    y=self._values(expr, x),
                    name="f′(x)" if is_derivative else "f(x)",
                    connectgaps=False,
                )
            )
            past = np.array([float(r[k]) for r in rows[:step] for k in keys if k in r])
            current = np.array([float(row[k]) for k in keys if k in row])
            fig.add_trace(
                go.Scatter(
                    x=past, y=self._values(expr, past), mode="markers", name="Recorded samples"
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=current,
                    y=self._values(expr, current),
                    mode="markers",
                    marker=dict(size=13, color="orange"),
                    name="Current samples",
                )
            )
            if "lower" in row and "upper" in row:
                fig.add_vrect(
                    x0=row["lower"],
                    x1=row["upper"],
                    fillcolor="royalblue",
                    opacity=0.12,
                    line_width=0,
                )
            if (
                self.result.bracket is not None
                and step == len(rows)
                and "bracketing" in derivative
            ):
                fig.add_vrect(
                    x0=self.result.bracket[0],
                    x1=self.result.bracket[1],
                    fillcolor="green",
                    opacity=0.18,
                    line_width=0,
                )
            if is_derivative:
                fig.add_hline(y=0, line_dash="dash", line_color="#a0a0a0")
                if "second_derivative" in row and ("next_x" in row or step < len(rows)):
                    a = float(row["x"])
                    b = float(row["next_x"] if "next_x" in row else rows[step]["x"])
                    g = float(self._values(expr, np.array([a]))[0])
                    slope = float(
                        self._values(sp.diff(expr, self.variables[0]), np.array([a]))[0]
                    )
                    fig.add_trace(
                        go.Scatter(x=[a, b], y=[g, g + slope * (b - a)], name="Newton tangent")
                    )
                elif "g_lower" in row and "g_upper" in row and "secant" in derivative:
                    ends = np.array([row["lower"], row["upper"]])
                    fig.add_trace(
                        go.Scatter(x=ends, y=self._values(expr, ends), name="Secant line")
                    )
            if step == len(rows) and final:
                fig.add_trace(
                    go.Scatter(
                        x=final,
                        y=self._values(expr, np.array(final)),
                        mode="markers",
                        marker=dict(symbol="star", size=15),
                        name="Returned point",
                    )
                )
            fig.update_layout(
                xaxis_title=str(self.variables[0]),
                yaxis_title="f′(x)" if is_derivative else "f(x)",
            )
        elif len(self.variables) == 2:
            points = [
                tuple(r[k]) for r in rows for k in ("previous", "point") if r.get(k) is not None
            ]
            if not points:
                raise ValueError("No recorded path")
            a, b = np.array(points).T
            x = self._axis(self.bounds(a), 80)
            y = self._axis(self.bounds(b), 80)
            xx, yy = np.meshgrid(x, y)
            z = self._values(self.expression, xx, yy)
            past = np.array(
                [
                    tuple(r[k])
                    for r in rows[:step]
                    for k in ("previous", "point")
                    if r.get(k) is not None
                ]
            )
            u, v = past.T
            if surface:
                fig.add_trace(go.Surface(x=x, y=y, z=z, opacity=0.75, name="Objective"))
                fig.add_trace(
                    go.Scatter3d(
                        x=u,
                        y=v,
                        z=self._values(self.expression, u, v),
                        mode="lines+markers",
                        name="Recorded path",
                        line=dict(width=6, color="#f59e0b"),
                        marker=dict(size=4),
                    )
                )
                fig.add_trace(
                    go.Scatter3d(
                        x=[u[0], u[-1]],
                        y=[v[0], v[-1]],
                        z=self._values(
                            self.expression, np.array([u[0], u[-1]]), np.array([v[0], v[-1]])
                        ),
                        mode="markers+text",
                        text=["Start", "Current"],
                        textposition="top center",
                        marker=dict(size=7, color=["#2563eb", "#10b981"]),
                        name="Start / current",
                    )
                )
                fig.update_layout(
                    scene=dict(
                        xaxis_title=str(self.variables[0]),
                        yaxis_title=str(self.variables[1]),
                        zaxis_title="f(x,y)",
                    )
                )
            else:
                fig.add_trace(go.Contour(x=x, y=y, z=z, name="Objective"))
                fig.add_trace(go.Scatter(x=u, y=v, mode="lines+markers", name="Recorded path"))
                fig.add_scatter(
                    x=[u[0], u[-1]],
                    y=[v[0], v[-1]],
                    mode="markers+text",
                    text=["Start", "Current"],
                    textposition="top center",
                    marker=dict(size=10, color=["#2563eb", "#10b981"]),
                    name="Start / current",
                )
                if row.get("pattern_point") is not None:
                    q = row["pattern_point"]
                    fig.add_trace(
                        go.Scatter(
                            x=[q[0]],
                            y=[q[1]],
                            mode="markers",
                            marker=dict(symbol="diamond", size=12),
                            name="Pattern trial",
                        )
                    )
                fig.update_layout(
                    xaxis_title=str(self.variables[0]), yaxis_title=str(self.variables[1])
                )
        else:
            raise ValueError("Interactive plots support one or two variables")
        fig.update_layout(
            title=f"{self.result.method.replace(chr(95), chr(32)).title()} — iteration {step}/{len(rows)}",
            hovermode="closest",
            height=550,
        )
        return fig

    # // Function Name : primary_figure
    # // Description   : Plot the chapter's method diagram from recorded numerical history.
    # // Input         : self, step, surface
    # // Output        : Plotly figure
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def primary_figure(self, step, surface=False):
        """Match the method's reference diagram before extra diagnostic views."""
        method = self.run.analysis.method
        if len(self.variables) != 1 or method not in ("newton_raphson", "bisection", "secant"):
            return self.figure(step, surface)
        if method == "secant":
            # Figure 2.11 shows both the objective curve and derivative secants.
            fig = self.figure(step)
            xs = np.asarray(fig.data[0].x, dtype=float)
            fig.add_trace(
                go.Scatter(
                    x=xs, y=self._values(self.expression, xs), name="f(x)", connectgaps=False
                )
            )
            derivative = sp.diff(self.expression, self.variables[0])
            sx, sy = [], []
            for row in self.result.iterations[:step]:
                endpoints = [row["lower"], row["upper"]]
                slopes = self._values(derivative, np.asarray(endpoints))
                sx.extend([*endpoints, None])
                sy.extend([*slopes, None])
            fig.add_scatter(
                x=sx,
                y=sy,
                mode="lines+markers",
                line=dict(dash="dot"),
                name="Recorded derivative secants",
            )
            fig.update_yaxes(title="f(x) and f′(x)")
            return fig

        # Figures 2.9 and 2.10 use the objective curve, not the derivative curve.
        fig = self.figure(step, objective_view=True)
        if method == "bisection":
            bounds = sorted(
                {
                    row[key]
                    for row in self.result.iterations[:step]
                    for key in ("lower", "upper")
                }
            )
            values = self._values(self.expression, np.asarray(bounds))
            fig.add_scatter(
                x=[x for x, y in zip(bounds, values)],
                y=values,
                mode="markers",
                marker=dict(symbol="line-ns-open", size=12),
                name="Recorded interval endpoints",
            )
            for x in bounds:
                fig.add_vline(x=x, line=dict(color="royalblue", width=1, dash="dot"))
        return fig

    # // Function Name : primary_description
    # // Description   : Explain the reference diagram without claiming a new numerical result.
    # // Input         : self, surface
    # // Output        : Text
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def primary_description(self, surface=False):
        descriptions = {
            "newton_raphson": "Objective curve with the recorded successive Newton–Raphson points.",
            "bisection": "Objective curve with evaluated midpoints and the progressively narrowed interval endpoints.",
            "secant": "Objective and derivative curves with the actual derivative secant segments and search points.",
        }
        return descriptions.get(self.run.analysis.method, self.description(surface))

    # //////////////////////////////////////////////////////////////
    # // Function Name : convergence_figure
    # // Description   : See docstring.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def convergence_figure(self):
        """Plot best sample per recorded row in the original objective orientation."""
        pairs = []
        for i, r in enumerate(self.result.iterations, 1):
            vals = [r[k] for k in ("fx", "f1", "f2", "fm", "f_mid") if r.get(k) is not None]
            if "next_fx" in r:
                pairs.append((i, r["next_fx"]))
            elif vals:
                pairs.append((i, (max if self.run.analysis.goal == "maximize" else min)(vals)))
        if not pairs:
            raise ValueError("No recorded objective values")
        return go.Figure(
            go.Scatter(x=[p[0] for p in pairs], y=[p[1] for p in pairs], mode="lines+markers")
        ).update_layout(
            title=(
                "Objective after each recorded update"
                if any("next_fx" in row for row in self.result.iterations)
                else "Best recorded sample per row"
            ),
            xaxis_title="Iteration",
            yaxis_title="Original objective",
        )

    # // Function Name : description
    # // Description   : Explain the displayed search diagram.
    # // Input         : surface
    # // Output        : str
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def description(self, surface=False):
        """Return a concise, method-specific explanation."""
        if len(self.variables) == 2:
            return (
                "The surface height represents the objective value; the line joins recorded search points."
                if surface
                else "Equal-value contours show the landscape; the line joins recorded points and a diamond marks a pattern trial when present."
            )
        return {
            "bisection": "The shaded interval brackets a zero of the slope; the orange midpoint tests which half to keep.",
            "secant": "The line joining endpoint slopes estimates where the derivative crosses zero; orange marks the current estimate.",
            "newton_raphson": "A tangent to the derivative curve estimates its next zero, where the objective may have a stationary point.",
            "golden_section": "Orange interior samples compare objective values to decide which part of the shaded interval to discard.",
            "interval_halving": "Three orange samples compare objective values to choose a smaller search interval.",
            "fixed_interval_bracketing": "Equally spaced samples search for a promising valley; the final green band marks the returned bracket.",
            "variable_interval_bracketing": "Expanding sampling steps search for a promising valley; the final green band marks the returned bracket.",
        }.get(
            self.result.method,
            "The curve shows objective values and the markers show recorded search points.",
        )

    # // Function Name : interval_figure
    # // Description   : Plot recorded search bounds.
    # // Input         : self
    # // Output        : Plotly Figure
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def interval_figure(self):
        """Show the recorded pre-step bounds without inventing missing data."""
        rows = [r for r in self.result.iterations if "lower" in r and "upper" in r]
        if not rows:
            raise ValueError("No recorded interval bounds")
        steps = [r["iteration"] for r in rows]
        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=steps, y=[r["lower"] for r in rows], name="Lower bound", mode="lines+markers"
            )
        )
        fig.add_trace(
            go.Scatter(
                x=steps,
                y=[r["upper"] for r in rows],
                name="Upper bound",
                mode="lines+markers",
                fill="tonexty",
            )
        )
        return fig.update_layout(
            title="Search interval before each step",
            xaxis_title="Iteration",
            yaxis_title="Search bound",
        )
