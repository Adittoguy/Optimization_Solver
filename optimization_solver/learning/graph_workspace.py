"""Reusable offline algebra and graphics workspace for two-variable models."""

import numpy as np
import sympy as sp
import plotly.graph_objects as go


class GraphWorkspace:
    """Separate visualization and inspection from numerical optimization."""

    COLORS = ("#4285f4", "#e05b50", "#a855f7", "#e0a020", "#0891b2", "#db2777")

    # // Function Name : intersections
    # // Description   : Return isolated real intersections of two selected boundaries.
    # // Input         : self, problem, first, second
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def intersections(self, problem, first, second):
        """Return isolated real intersections of two selected boundaries."""
        if first == second:
            return [], "Select two different boundaries."
        x, y = problem.variables
        a, b = (problem.constraints[i].expression for i in (first, second))
        if not a.free_symbols or not b.free_symbols:
            return [], "A constant constraint is not a curve."
        try:
            roots = sp.solve([a, b], (x, y), dict=True)
        except (NotImplementedError, ValueError):
            return [], "Symbolic intersection unavailable."
        points = []
        for root in roots:
            if x not in root or y not in root or root[x].free_symbols or root[y].free_symbols:
                return [], "Non-isolated intersection; no unique point."
            try:
                p = tuple(float(root[v]) for v in (x, y))
            except (TypeError, ValueError, OverflowError):
                continue
            if np.isfinite(p).all():
                points.append(p)
        return points, (
            "Isolated real intersections" if points else "No isolated real intersections found."
        )

    # // Function Name : polygon
    # // Description   : Clip the viewing square against linear inequalities, without changing the model.
    # // Input         : self, problem, extent
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def polygon(self, problem, extent):
        """Clip the viewing square against linear inequalities, without changing the model."""
        poly = [(-extent, -extent), (extent, -extent), (extent, extent), (-extent, extent)]
        x, y = problem.variables
        for c in problem.constraints:
            if sp.Poly(c.expression, x, y).total_degree() > 1:
                return None
            for expr in (c.expression, -c.expression) if c.equality else (c.expression,):
                a, b, k = map(float, (expr.coeff(x), expr.coeff(y), expr.subs({x: 0, y: 0})))
                new = []
                for p, q in zip(poly, poly[1:] + poly[:1]):
                    u = a * p[0] + b * p[1] + k
                    v = a * q[0] + b * q[1] + k
                    if u <= 0:
                        new.append(p)
                    if (u <= 0) != (v <= 0):
                        t = u / (u - v)
                        new.append(tuple(p[i] + t * (q[i] - p[i]) for i in (0, 1)))
                poly = new
        return poly

    # // Function Name : figure
    # // Description   : Build an equal-scale interactive graph with independent display toggles.
    # // Input         : self, problem, result, extent, visible, level, region, individual, selected, theme, revision
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def figure(
        self,
        problem,
        result,
        extent,
        visible=None,
        level=None,
        region=True,
        individual=False,
        selected=(),
        theme="Dark",
        revision="graph",
        simplex_path=(),
    ):
        """Build an equal-scale interactive graph with independent display toggles."""
        a = np.linspace(-extent, extent, 301)
        X, Y = np.meshgrid(a, a)
        fig = go.Figure()
        mask = np.ones(X.shape, dtype=bool)
        visible = set(range(len(problem.constraints))) if visible is None else set(visible)

        # // Function Name : values
        # // Description   : Evaluate a polynomial on the plotting grid.
        # // Input         : expr
        # // Output        : See docstring.
        # // Author        : Aditya Bhaskar Sanap
        # // Date          : 05/12/2026
        def values(expr):
            """Evaluate a polynomial on the plotting grid."""
            return np.broadcast_to(
                np.asarray(sp.lambdify(problem.variables, expr, "numpy")(X, Y), dtype=float),
                X.shape,
            )

        for i, c in enumerate(problem.constraints):
            z = values(c.expression)
            valid = np.abs(z) <= 1e-7 if c.equality else z <= 1e-7
            mask &= valid
            color = self.COLORS[i % len(self.COLORS)]
            if i not in visible:
                continue
            if individual and not c.equality:
                fig.add_trace(
                    go.Heatmap(
                        x=a,
                        y=a,
                        z=np.where(valid, 1.0, np.nan),
                        colorscale=[[0, color], [1, color]],
                        opacity=0.09,
                        showscale=False,
                        hoverinfo="skip",
                        name=c.source + " shading",
                    )
                )
            if z.min() <= 0 <= z.max() and z.min() != z.max():
                fig.add_trace(
                    go.Contour(
                        x=a,
                        y=a,
                        z=z,
                        contours=dict(start=0, end=0, size=1, coloring="lines"),
                        line=dict(color=color, width=2),
                        showscale=False,
                        name=c.source,
                        showlegend=True,
                        hoverinfo="skip",
                    )
                )
        if region:
            poly = self.polygon(problem, extent)
            if poly:
                pts = poly + [poly[0]]
                area = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:]))) / 2
                if area <= 1e-12:
                    fig.add_scatter(
                        x=[p[0] for p in pts],
                        y=[p[1] for p in pts],
                        mode="lines+markers",
                        line=dict(color="#10b981", width=4),
                        name="Feasible segment or point (clipped)",
                    )
                else:
                    fig.add_scatter(
                        x=[p[0] for p in pts],
                        y=[p[1] for p in pts],
                        fill="toself",
                        fillcolor="rgba(16,185,129,.18)",
                        line=dict(color="#10b981"),
                        name="Feasible region (clipped)",
                    )
            elif poly is None and mask.any():
                fig.add_trace(
                    go.Heatmap(
                        x=a,
                        y=a,
                        z=np.where(mask, 1.0, np.nan),
                        colorscale=[[0, "#10b981"], [1, "#10b981"]],
                        opacity=0.2,
                        showscale=False,
                        hoverinfo="skip",
                        name="Sampled feasible region",
                    )
                )
        z = values(problem.objective)
        if level is not None and z.min() <= level <= z.max() and z.min() != z.max():
            fig.add_trace(
                go.Contour(
                    x=a,
                    y=a,
                    z=z,
                    contours=dict(start=level, end=level, size=1, coloring="lines"),
                    line=dict(color="#a855f7", width=3, dash="dash"),
                    showscale=False,
                    name="Objective level",
                    showlegend=True,
                )
            )
        points = [r["point"] for r in result.candidates if r["feasible"]]
        if points:
            fig.add_scatter(
                x=[p[0] for p in points],
                y=[p[1] for p in points],
                text=[f"P{i+1}" for i in range(len(points))],
                mode="markers+text",
                textposition="top right",
                name="Feasible candidates",
                customdata=[
                    float(problem.objective.subs(dict(zip(problem.variables, p))))
                    for p in points
                ],
                hovertemplate="x₁=%{x:.6g}<br>x₂=%{y:.6g}<br>f=%{customdata:.6g}<extra></extra>",
            )
        if simplex_path:
            fig.add_scatter(
                x=[point[0] for point in simplex_path],
                y=[point[1] for point in simplex_path],
                mode="lines+markers",
                line=dict(width=3, dash="dot", color="#f59e0b"),
                name="Simplex corner path",
                text=[f"Phase II tableau {i + 1}" for i in range(len(simplex_path))],
                hovertemplate="%{text}<br>x₁=%{x:.6g}<br>x₂=%{y:.6g}<extra></extra>",
            )
        if result.point is not None:
            fig.add_scatter(
                x=[result.point[0]],
                y=[result.point[1]],
                mode="markers",
                marker=dict(size=13, color="#10b981", symbol="diamond"),
                name=(
                    "Best point"
                    if result.status in ("optimal", "multiple")
                    else "Best candidate (not certified)"
                ),
            )
        if selected:
            fig.add_scatter(
                x=[p[0] for p in selected],
                y=[p[1] for p in selected],
                mode="markers",
                marker=dict(size=12, color="#f59e0b", symbol="x"),
                name="Inspected points",
            )
        fig.update_layout(
            template="plotly_dark" if theme == "Dark" else "plotly_white",
            height=610,
            dragmode="pan",
            uirevision=revision,
            margin=dict(l=35, r=15, t=15, b=35),
            legend=dict(orientation="h", y=-0.13),
            xaxis=dict(title=str(problem.variables[0]), range=[-extent, extent], zeroline=True),
            yaxis=dict(
                title=str(problem.variables[1]),
                range=[-extent, extent],
                scaleanchor="x",
                scaleratio=1,
                zeroline=True,
            ),
        )
        return fig

    # // Function Name : render
    # // Description   : Display the Chapter 4 graphical procedure.
    # // Input         : self, st, problem, result, key
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def render(self, st, problem, result, key="u4_geo", *, simplex_path=()):
        """Plot constraints, feasible space and the calculated objective level."""
        left, right = st.columns([1, 2])
        with left:
            st.subheader("Constraints")
            for c in problem.constraints:
                st.write(c.source)
            st.subheader("Check point feasibility")
            x = st.number_input("x₁", value=0.0, key=key + "_x")
            y = st.number_input("x₂", value=0.0, key=key + "_y")
            st.write("Feasible" if problem.feasible((x, y)) else "Infeasible")
        with right:
            extent = min(
                1e8,
                max(
                    [10.0]
                    + [
                        abs(v) * 1.2
                        for row in result.candidates
                        if row["feasible"]
                        for v in row["point"]
                    ]
                    + [abs(v) * 1.2 for v in (result.point or ())]
                    + [abs(v) * 1.2 for point in simplex_path for v in point]
                ),
            )
            level = (
                result.value if result.status in ("optimal", "multiple", "candidate") else None
            )
            fig = self.figure(
                problem,
                result,
                extent,
                level=level,
                selected=[(x, y)],
                revision=key,
                simplex_path=simplex_path,
            )
            st.plotly_chart(
                fig,
                key=key + "_plot",
                config={
                    "scrollZoom": True,
                    "displaylogo": False,
                    "modeBarButtonsToRemove": ["lasso2d", "select2d"],
                },
                width="stretch",
            )
            st.caption(
                "Feasible region and objective boundary. Curved regions are sampled; equality regions may be thin."
            )
