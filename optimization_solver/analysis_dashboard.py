"""Presentation-only mathematical dashboard for Streamlit."""

from dataclasses import asdict
import numpy as np
import sympy as sp
import plotly.graph_objects as go
from .number_formatter import format_value
from .ui_components import compact_figure, record_table
from .expression_parser import ExpressionParser


class AnalysisDashboard:
    """Render symbolic evidence without changing the solver or its decisions."""

    # // Function Name : figure
    # // Description   : Plot a scalar objective or derivative on a finite interval.
    # // Input         : expression, variable, lower, upper, label
    # // Output        : Plotly figure
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    @staticmethod
    def figure(expression, variable, lower, upper, label):
        """Sample real finite values; never use samples as mathematical proof."""
        xs = np.linspace(lower, upper, 501)
        ys = []
        for x in xs:
            try:
                y = float(expression.subs(variable, float(x)))
                ys.append(y if np.isfinite(y) else None)
            except (ValueError, TypeError, OverflowError):
                ys.append(None)
        fig = go.Figure(go.Scatter(x=xs, y=ys, mode="lines", connectgaps=False, name=label))
        fig.update_layout(
            xaxis_title=str(variable),
            yaxis_title=label,
            height=360,
            margin=dict(l=15, r=15, t=20, b=15),
            hovermode="closest",
        )
        return fig

    # // Function Name : render
    # // Description   : Display equations, properties, graphs and developer details.
    # // Input         : st, profile, bounds
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def render(self, st, profile, bounds=None, digits=6):
        """Present verified properties and clearly distinguish unknown results."""
        f = ExpressionParser().parse(profile.expression)
        xs = sorted(f.free_symbols, key=lambda x: x.name)
        g = [sp.diff(f, x) for x in xs]
        h = sp.hessian(f, xs)
        st.subheader("Understand your function")
        st.latex(r"f(" + ",".join(map(sp.latex, xs)) + ")=" + sp.latex(f))
        st.caption(
            f"{len(xs)} variable(s) · {profile.goal.capitalize()} · Scope: "
            + (f"[{bounds[0]:g}, {bounds[1]:g}]" if bounds else "Unbounded analysis scope")
        )
        cards = [
            ("Curvature", profile.curvature),
            ("Function behaviour", profile.unimodality),
            ("Continuity", profile.continuity),
            ("Differentiability", profile.differentiability),
        ]
        for i in range(0, 4, 2):
            for col, (label, value) in zip(st.columns(2), cards[i : i + 2]):
                with col:
                    with st.container(border=True):
                        st.caption(label)
                        st.markdown("**" + value.capitalize() + "**")
        st.markdown("**Mathematical interpretation**")
        if profile.curvature == "convex" and profile.goal == "minimize":
            st.write(
                "Convexity supports minimization: a local minimum on a convex feasible scope is global on that scope. Uniqueness is not implied."
            )
        elif profile.curvature == "concave" and profile.goal == "maximize":
            st.write(
                "Concavity supports maximization: a local maximum on a convex feasible scope is global on that scope."
            )
        else:
            st.write("The reported properties do not establish a unique global optimum.")
        if "unknown" in (
            profile.continuity,
            profile.differentiability,
            profile.curvature,
            profile.unimodality,
        ):
            st.caption("Unknown means the analyzer could not establish this property.")
        overview, calculus = st.tabs(["Function behaviour", "Mathematical details"])
        with overview:
            st.markdown("**Stationary points**")
            st.write(
                "; ".join(profile.stationary_points)
                or "None reported (may be absent or unresolved)."
            )
            st.caption("Stationary points are candidates, not automatically optima.")
            if len(xs) == 1 and bounds and profile.continuity == "continuous":
                options = ["Objective"]
                if profile.differentiability == "twice differentiable":
                    options += ["First derivative", "Second derivative"]
                choice = st.radio("Explore", options, horizontal=True)
                expr = {"Objective": f, "First derivative": g[0], "Second derivative": h[0, 0]}[
                    choice
                ]
                st.latex(sp.latex(expr))
                fig = self.figure(expr, xs[0], *bounds, choice)
                if choice == "Objective":
                    for point in profile.stationary_points:
                        try:
                            x = float(ExpressionParser().parse(point))
                            y = float(f.subs(xs[0], x))
                            if bounds[0] <= x <= bounds[1] and np.isfinite(y):
                                fig.add_scatter(
                                    x=[x], y=[y], mode="markers", name=f"Stationary: {x:g}"
                                )
                        except (ValueError, TypeError, OverflowError):
                            pass
                st.caption(
                    {
                        "Objective": "Shows the objective across the search interval.",
                        "First derivative": "Shows slope and stationary point candidates.",
                        "Second derivative": "Shows curvature across the search interval.",
                    }[choice]
                )
                st.plotly_chart(compact_figure(fig, digits), width="stretch")
                x = st.slider(
                    "Explore variable",
                    float(bounds[0]),
                    float(bounds[1]),
                    float(sum(bounds) / 2),
                    key="analysis_explore_" + str(bounds),
                )
                for col, label, e in zip(
                    st.columns(3),
                    ["Objective", "First derivative", "Second derivative"],
                    [f, g[0], h[0, 0]],
                ):
                    try:
                        if (
                            label != "Objective"
                            and profile.differentiability != "twice differentiable"
                        ):
                            raise ValueError("Derivative not established")
                        v = float(e.subs(xs[0], x))
                        value = format_value(v, digits) if np.isfinite(v) else "Unavailable"
                    except (ValueError, TypeError, OverflowError):
                        value = "Unavailable"
                    col.metric(label, value)
            else:
                st.info(
                    "Graph preview requires a continuous scalar function and finite search interval. Existing solver graphs remain available after solving."
                )
        with calculus:
            st.markdown("**Domain**")
            st.write(profile.domain)
            st.markdown("**First derivative / Gradient**")
            st.latex(sp.latex(g[0] if len(xs) == 1 else sp.Matrix(g)))
            st.markdown("**Second derivative / Hessian**")
            st.latex(sp.latex(h[0, 0] if len(xs) == 1 else h))
            for note in profile.notes:
                st.caption(note)
        with st.expander("Developer details"):
            record_table(st, asdict(profile), digits)
