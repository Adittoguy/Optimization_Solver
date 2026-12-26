"""Interactive Chapter 3 laboratories, sections introduction through 3.3."""

import numpy as np
import sympy as sp
import plotly.graph_objects as go
from .gradient import GradientProblem


class GradientLabs:
    """Render source examples and custom polynomial problems."""

    PRESETS = {
        "3.1": [("(x1-2)^2+x2^2", "1,1", "-2,2"), ("0.1*x1^2-3*x2^2-10", "4,1", "1,2")],
        "3.2": [
            ("0.5*x1^2+x2^2-x1*x2-7*x1-7*x2", "1,1", "7,6"),
            ("x1^2+x2^2+x3^2", "1,2,-1", "-2,-4,2"),
        ],
        "3.3": [("x1^2+2*x2^2-4*x1-2*x1*x2", "1,1", ""), ("3*x1^2+x2^2", "4,4", "")],
    }

    # // Function Name : intro
    # // Description   : Explore the two textbook functions and their tangent slopes.
    # // Input         : self, st
    # // Output        : Computed result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def intro(self, st):
        """Explore the two textbook functions and their tangent slopes."""
        mode = st.radio(
            "Function", ("Unimodal (Eq. 3.1)", "Multimodal (Eq. 3.2)"), key="u3_intro_mode"
        )
        x = sp.Symbol("x", real=True)
        f, lo, hi = (
            (x * x - 6 * x + 7, 0.0, 6.0)
            if mode.startswith("Unimodal")
            else (10 + x * x - 10 * sp.cos(2 * sp.pi * x), -5.12, 5.12)
        )
        p = st.slider("Current solution point", lo, hi, 2.0, step=0.01, key="u3_intro_point")
        fn = sp.lambdify(x, f, "numpy")
        slope = float(sp.diff(f, x).subs(x, p))
        t = np.linspace(lo, hi, 500)
        y = float(fn(p))
        fig = go.Figure(go.Scatter(x=t, y=fn(t), name="Objective"))
        fig.add_scatter(x=[p], y=[y], mode="markers", name="Current point")
        q = np.linspace(max(lo, p - 0.5), min(hi, p + 0.5), 20)
        fig.add_scatter(x=q, y=y + slope * (q - p), name="Tangent")
        st.plotly_chart(fig, width="stretch", key="u3_intro_chart")
        st.write(f"f(x) = {y:.6g}; gradient = {slope:.6g}")
        st.caption(
            "The tangent slope indicates the local direction of increase. A zero slope identifies a stationary candidate, not necessarily an optimum."
        )

    # // Function Name : line_details
    # // Description   : Display coordinate substitution, necessity and sufficiency calculations.
    # // Input         : self, st, problem, line
    # // Output        : Computed result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def line_details(self, st, problem, line):
        """Display coordinate substitution, necessity and sufficiency calculations."""
        for i, coord in enumerate(line["coordinates"], 1):
            st.latex(rf"x_{{{i}}}^{{(k+1)}}={sp.latex(coord)}")
        st.latex(r"f(\alpha)=" + sp.latex(line["phi"]))
        st.latex(r"f'(\alpha)=" + sp.latex(line["first"]) + "=0")
        st.latex(r"\alpha=" + sp.latex(line["alpha"]))
        st.latex(
            r"f''(\alpha)="
            + sp.latex(line["second"])
            + ";\\quad "
            + sp.latex(line["curvature"])
            + ">0"
        )
        st.write(f"Necessity residual: {float(line['residual']):.6g}; sufficiency satisfied.")
        st.latex(r"x^{(k+1)}=" + sp.latex(line["updated"]))
        st.write(f"Updated objective: {float(line['value']):.8g}")

    # // Function Name : plots
    # // Description   : Draw contour and surface for two-variable objectives and supplied path.
    # // Input         : self, st, problem, points, key
    # // Output        : Computed result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def plots(self, st, problem, points, key, *, contour_first=False):
        """Draw contour and surface for two-variable objectives and supplied path."""
        if len(problem.variables) != 2:
            st.caption(
                "Surface and contour plots require two variables; calculations support higher dimensions."
            )
            return
        p = np.array(points, dtype=float)
        low = p.min(axis=0) - 2
        high = p.max(axis=0) + 2
        a = np.linspace(low[0], high[0], 65)
        b = np.linspace(low[1], high[1], 65)
        X, Y = np.meshgrid(a, b)
        fn = sp.lambdify(problem.variables, problem.expression, "numpy")
        Z = np.broadcast_to(fn(X, Y), X.shape)
        contour = go.Figure(go.Contour(x=a, y=b, z=Z))
        contour.add_scatter(x=p[:, 0], y=p[:, 1], mode="lines+markers", name="Search path")
        contour.add_scatter(
            x=p[[0, -1], 0],
            y=p[[0, -1], 1],
            mode="markers+text",
            text=["Start", "Last point"],
            textposition="top center",
            marker=dict(size=10, color=["#2563eb", "#10b981"]),
            name="Start / last",
        )
        contour.update_layout(
            xaxis_title=str(problem.variables[0]), yaxis_title=str(problem.variables[1])
        )
        surface = go.Figure(go.Surface(x=X, y=Y, z=Z))
        surface.add_scatter3d(
            x=p[:, 0],
            y=p[:, 1],
            z=np.broadcast_to(fn(p[:, 0], p[:, 1]), (len(p),)),
            mode="lines+markers",
            name="Search path",
        )
        surface.add_scatter3d(
            x=p[[0, -1], 0],
            y=p[[0, -1], 1],
            z=np.broadcast_to(fn(p[[0, -1], 0], p[[0, -1], 1]), (2,)),
            mode="markers+text",
            text=["Start", "Last point"],
            marker=dict(size=6, color=["#2563eb", "#10b981"]),
            name="Start / last",
        )
        surface.update_layout(
            scene=dict(
                xaxis_title=str(problem.variables[0]),
                yaxis_title=str(problem.variables[1]),
                zaxis_title="f(x)",
            )
        )
        plots = (
            (surface, key + "_surface", "Function surface and recorded search path."),
            (
                contour,
                key + "_contour",
                "Contour lines connect equal objective values; markers show the search path.",
            ),
        )
        if contour_first:
            plots = tuple(reversed(plots))
        for figure, chart_key, explanation in plots:
            st.caption(explanation)
            st.plotly_chart(figure, width="stretch", key=chart_key)

    # // Function Name : render
    # // Description   : Render example selection, editable inputs and mathematical results.
    # // Input         : self, st, section
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def render(self, st, section):
        """Render example selection, editable inputs and mathematical results."""
        if section == "Introduction":
            self.intro(st)
            return
        if section not in self.PRESETS:
            return
        idx = st.radio(
            "Worked example",
            (0, 1),
            format_func=lambda i: f"Example 3.{i+1}",
            key="u3_example_" + section,
        )
        source, point, direction = self.PRESETS[section][idx]
        key = "u3_" + section + "_" + str(idx)
        source = st.text_input("Objective f(x)", source, key=key + "_f")
        point = st.text_input("Initial point (comma separated)", point, key=key + "_x")
        if section != "3.3":
            direction = st.text_input("Direction (comma separated)", direction, key=key + "_d")
        else:
            epsilon = st.number_input(
                "Accuracy ε", min_value=0.000001, value=0.09, format="%.6f", key=key + "_eps"
            )
            with st.expander("Advanced settings"):
                limit = st.number_input(
                    "Maximum iterations",
                    min_value=1,
                    max_value=100,
                    value=40,
                    key=key + "_limit",
                )
        if not st.checkbox("Calculate and display solution", value=False, key=key + "_run"):
            return
        try:
            x = [float(v) for v in point.split(",")]
            problem = GradientProblem(source, len(x))
            st.latex(r"c=\nabla f=" + sp.latex(problem.gradient))
            if section != "3.3":
                d = [float(v) for v in direction.split(",")]
                c, dot = problem.direction(x, d)
                st.latex(r"c=" + sp.latex(c) + r",\quad d=" + sp.latex(problem.vector(d)))
                st.latex(r"c\cdot d=" + sp.latex(dot))
                st.write(
                    "Descent direction"
                    if dot < 0
                    else "Ascent direction" if dot > 0 else "Zero directional derivative"
                )
                if section == "3.2":
                    line = problem.line_search(x, d)
                    self.line_details(st, problem, line)
                    st.caption(
                        "Positive-ray analytical search; α is not capped at 1 because the chapter examples exceed that bound."
                    )
                    a = np.linspace(0, max(1.0, float(line["alpha"]) * 1.5), 150)
                    fn = sp.lambdify(problem.alpha, line["phi"], "numpy")
                    fig = go.Figure(go.Scatter(x=a, y=fn(a)))
                    fig.add_scatter(
                        x=[float(line["alpha"])],
                        y=[float(line["value"])],
                        mode="markers",
                        name="Selected step",
                    )
                    end = list(line["updated"])
                else:
                    end = list(problem.vector(x) + problem.vector(d))
                self.plots(st, problem, [x, end], key)
                if section == "3.2":
                    st.caption(
                        "Additional line-search view: the restricted objective determines the step size."
                    )
                    st.plotly_chart(fig, width="stretch", key=key + "_line")
            else:
                result = problem.steepest(x, epsilon, int(limit))
                rows = result["rows"]
                st.write(result["message"])
                st.write(
                    f"Final point: {tuple(float(v) for v in result['point'])}; f = {float(result['value']):.8g}; gradient length = {result['norm']:.6g}"
                )
                table = []
                for row in rows:
                    table.append(
                        {
                            "Iteration": row["k"],
                            "Solution point": str(tuple(float(v) for v in row["point"])),
                            "Gradient vector": str(tuple(float(v) for v in row["gradient"])),
                            "Length of gradient vector": row["norm"],
                            "Search direction": str(tuple(float(v) for v in row["direction"])),
                            "Step size": float(row["alpha"]),
                            "Necessity and sufficiency condition": f"f′={float(row['residual']):.3g}; f″={float(row['curvature']):.6g}",
                            "Updated solution point": str(
                                tuple(float(v) for v in row["updated"])
                            ),
                            "Objective function value": float(row["value"]),
                        }
                    )
                if rows:
                    st.dataframe(table, width="stretch")
                    k = st.selectbox(
                        "Inspect iteration", tuple(range(len(rows))), key=key + "_iteration"
                    )
                    row = rows[k]
                    st.write("Step 1: Initialize k = 0 and the supplied point.")
                    st.latex(r"\text{Step 2: }c^{(k)}=" + sp.latex(row["gradient"]))
                    st.latex(
                        r"\text{Step 3: }\|c^{(k)}\|="
                        + sp.latex(sp.sqrt(row["gradient"].dot(row["gradient"])))
                        + r">\varepsilon"
                    )
                    st.latex(r"\text{Step 4: }d^{(k)}=-c^{(k)}=" + sp.latex(row["direction"]))
                    st.write("Step 5: Determine the step size analytically.")
                    self.line_details(st, problem, row)
                    st.write("Step 6: Update the solution point and increment k.")
                self.plots(st, problem, [x] + [list(r["updated"]) for r in rows], key)
                if rows:
                    fig = go.Figure(
                        go.Scatter(
                            x=list(range(len(rows) + 1)),
                            y=[float(problem.value(problem.vector(x)))]
                            + [float(r["value"]) for r in rows],
                            mode="lines+markers",
                        )
                    )
                    st.plotly_chart(fig, width="stretch", key=key + "_convergence")
                    st.caption(
                        "Objective value after each update; a decreasing curve indicates progress."
                    )
        except Exception as exc:
            st.error(f"Calculation unavailable: {exc}")
