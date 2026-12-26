"""Interactive chapter-one laboratories; numerical models are independent of Streamlit."""

import math
import itertools
import numpy as np
import plotly.graph_objects as go


class LearningModels:
    """Pure mathematical models for the textbook examples."""

    # // Function Name : box
    # // Description   : Return volume and analytic optimal cut.
    # // Input         : w,b,x
    # // Output        : Computed mathematical result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    @staticmethod
    def box(w, b, x):
        """Return volume and analytic optimal cut."""
        return x * (w - 2 * x) * (b - 2 * x), (w + b - math.sqrt(w * w - w * b + b * b)) / 6

    # // Function Name : beam
    # // Description   : Return cost and inequality residuals from equations 1.31–1.33.
    # // Input         : b,h,a
    # // Output        : Computed mathematical result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    @staticmethod
    def beam(b, h, a):
        """Return cost and inequality residuals from equations 1.31–1.33."""
        return 29.4 * a + 0.6 * b * h, b / h - 4, 180 + 7.375 * a * a / h - a * b

    # // Function Name : tours
    # // Description   : Count cycles with a fixed starting city.
    # // Input         : n, symmetric=True
    # // Output        : Computed mathematical result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    @staticmethod
    def tours(n, symmetric=True):
        """Count cycles with a fixed starting city."""
        return math.factorial(n - 1) // (2 if symmetric and n > 2 else 1)

    # // Function Name : route
    # // Description   : Compute Euclidean length of a closed tour.
    # // Input         : points, order
    # // Output        : Computed mathematical result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    @staticmethod
    def route(points, order):
        """Compute Euclidean length of a closed tour."""
        p = np.asarray(points)[list(order) + [order[0]]]
        return float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())

    # // Function Name : curvature
    # // Description   : Classify curvature and compare a chord sample independently.
    # // Input         : kind, a, b, t
    # // Output        : Curvature classification and chord sample data
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    @staticmethod
    def curvature(kind, a, b, t):
        """Classify the selected interval analytically, not from a single sample."""
        if not all(math.isfinite(v) for v in (a, b, t)) or not 0 <= t <= 1:
            raise ValueError("Finite endpoints and a weight in [0,1] are required.")
        lo, hi = sorted((a, b))
        if kind == "Quadratic (1.11)":
            f = lambda x: 3 * x * x + 7 * x + 2
            derivative = "6"
            overall = interval = "Strictly convex"
            gap = 3 * t * (1 - t) * (b - a) ** 2
        elif kind == "Projectile (1.4)":
            f = lambda x: 3 + 14 * x - 5 * x * x
            derivative = "-10"
            overall = interval = "Strictly concave"
            gap = -5 * t * (1 - t) * (b - a) ** 2
        elif kind == "Cubic (1.12)":
            f = lambda x: x**3 - 9 * x + 5
            derivative = "6x"
            overall = "Neither convex nor concave on the displayed domain"
            interval = (
                "Strictly concave"
                if hi <= 0
                else "Strictly convex" if lo >= 0 else "Neither convex nor concave"
            )
            gap = t * (1 - t) * (b - a) ** 2 * ((2 - t) * a + (1 + t) * b)
        else:
            raise ValueError("Unknown function.")
        if a == b:
            interval = "Single point — no nontrivial interval"
        p = (1 - t) * a + t * b
        value = f(p)
        chord = (1 - t) * f(a) + t * f(b)
        tol = 1e-12 * max(1.0, abs(value), abs(chord))
        relation = "equal" if abs(gap) <= tol else "below" if gap > 0 else "above"
        return overall, interval, derivative, p, value, chord, relation


class VisualLabs:
    """Render bounded, responsive learning experiments."""

    # // Function Name : plot
    # // Description   : Display a labeled Plotly figure.
    # // Input         : self,st,fig,key,x='x',y='f(x)'
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def plot(self, st, fig, key, x="x", y="f(x)"):
        """Display a labeled Plotly figure."""
        fig.update_layout(
            height=460,
            xaxis_title=x,
            yaxis_title=y,
            margin=dict(l=35, r=25, t=35, b=65),
            legend=dict(orientation="h", y=-0.23),
            hovermode="closest",
            colorway=["#2563eb", "#d97706", "#059669", "#9333ea"],
        )
        st.plotly_chart(fig, width="stretch", key="u1_chart_" + key)

    # // Function Name : curve
    # // Description   : Plot a function and selected point.
    # // Input         : self,st,x,y,p,q,key
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def curve(self, st, x, y, p, q, key):
        """Plot a function and selected point."""
        fig = go.Figure(go.Scatter(x=x, y=y, name="Function"))
        fig.add_scatter(
            x=[p], y=[q], mode="markers", name="Selected point", marker=dict(size=12)
        )
        self.plot(st, fig, key)

    # // Function Name : box
    # // Description   : Explore Problem 1.1 using sheet dimensions and cut length.
    # // Input         : self,st
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def box(self, st):
        """Explore Problem 1.1 using sheet dimensions and cut length."""
        st.markdown("**Problem 1.1 — Sheet metal box**")
        st.write(
            "Cut equal squares from each corner and fold the remaining sides upward. The cut becomes the height, while both base dimensions shrink by twice the cut; this creates a volume trade-off."
        )
        st.latex(r"V=x(w-2x)(b-2x)")
        w = st.slider("Width", 2.0, 12.0, 7.0, key="u1_bw")
        b = st.slider("Breadth", 2.0, 12.0, 5.0, key="u1_bb")
        fraction = st.slider("Cut as fraction of maximum", 0.0, 1.0, 0.4, key="u1_bcut")
        x = fraction * min(w, b) / 2
        v, opt = LearningModels.box(w, b, x)
        st.metric("Volume", f"{v:.4g}")
        st.write(f"Optimal cut: {opt:.4g}. Larger cuts eventually reduce the base area.")
        st.write(
            f"Base dimensions: {w-2*x:.3f} × {b-2*x:.3f}; height: {x:.3f}. Volume efficiency: {100*v/LearningModels.box(w,b,opt)[0]:.1f}%."
        )
        net = go.Figure()
        net.add_shape(
            type="rect",
            x0=0,
            y0=0,
            x1=w,
            y1=b,
            fillcolor="rgba(37,99,235,.18)",
            line_color="#2563eb",
        )
        for cx, cy in [(0, 0), (w - x, 0), (0, b - x), (w - x, b - x)]:
            net.add_shape(
                type="rect",
                x0=cx,
                y0=cy,
                x1=cx + x,
                y1=cy + x,
                fillcolor="rgba(220,38,38,.55)",
                line_color="#dc2626",
            )
        for xx in [x, w - x]:
            net.add_shape(type="line", x0=xx, x1=xx, y0=x, y1=b - x, line_dash="dash")
        for yy in [x, b - x]:
            net.add_shape(type="line", x0=x, x1=w - x, y0=yy, y1=yy, line_dash="dash")
        net.update_xaxes(range=[-0.5, w + 0.5])
        net.update_yaxes(range=[-0.5, b + 0.5], scaleanchor="x")
        st.caption("Red squares are removed; dashed lines indicate folds.")
        self.plot(st, net, "box_net", "Sheet width", "Sheet breadth")
        if 0 < x < min(w, b) / 2:
            l = w - 2 * x
            d = b - 2 * x
            fig = go.Figure(
                go.Mesh3d(
                    x=[0, l, l, 0, 0, l, l, 0],
                    y=[0, 0, d, d, 0, 0, d, d],
                    z=[0, 0, 0, 0, x, x, x, x],
                    i=[0, 0, 0, 0, 1, 1, 2, 2, 3, 3],
                    j=[1, 2, 1, 5, 2, 6, 3, 7, 0, 4],
                    k=[2, 3, 5, 4, 6, 5, 7, 6, 4, 7],
                    opacity=0.6,
                )
            )
            fig.update_layout(scene=dict(aspectmode="data"), height=350)
            st.plotly_chart(fig, width="stretch", key="u1_box3d")
        else:
            st.info("Endpoint: degenerate box, not a physical design.")

        z = np.linspace(0, min(w, b) / 2, 301)
        fig = go.Figure(go.Scatter(x=z, y=z * (w - 2 * z) * (b - 2 * z), name="Volume"))
        fig.add_scatter(
            x=[x], y=[v], mode="markers", name="Selected", marker=dict(color="#d97706", size=12)
        )
        fig.add_scatter(
            x=[opt],
            y=[LearningModels.box(w, b, opt)[0]],
            mode="markers",
            name="Global maximum",
            marker=dict(color="#059669", size=13, symbol="diamond"),
        )
        st.caption(
            "The curve rises as height increases, then falls as the base shrinks. The green diamond marks the largest volume; the selected point shows your current design."
        )
        self.plot(st, fig, "box", "Cut", "Volume")

    # // Function Name : aquarium
    # // Description   : Evaluate aquarium dimensions and volume feasibility.
    # // Input         : self,st
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def aquarium(self, st):
        """Evaluate aquarium dimensions and volume feasibility."""
        st.markdown("**Problem 1.2 — Aquarium**")
        st.latex(r"C=wb+2bh+2wh,\quad wbh\geq300")
        st.write(
            "Minimize glass area as a proxy for cost, assuming uniform cost per unit area and an open top. The base contributes wb and the four walls contribute 2bh + 2wh; volume must reach 300 cm³."
        )
        st.caption(
            "Height limit: 100 cm, following Eq. 1.11 and Section 1.4.3. The accompanying text instead specifies 10 cm."
        )
        cap = 100
        w = st.slider("Width (cm)", 40.0, 60.0, 40.0, key="u1_aw")
        b = st.slider("Breadth (cm)", 20.0, 45.0, 20.0, key="u1_ab")
        h = st.slider("Height (cm)", 0.0, float(cap), 0.5, key="u1_ah" + str(cap))
        st.metric("Glass area (cm²)", f"{w*b+2*b*h+2*w*h:.4g}")
        st.write(
            f"Volume: {w*b*h:.4g} cm³ — " + ("feasible" if w * b * h >= 300 else "infeasible")
        )
        tank = go.Figure(
            go.Mesh3d(
                x=[0, w, w, 0, 0, w, w, 0],
                y=[0, 0, b, b, 0, 0, b, b],
                z=[0, 0, 0, 0, h, h, h, h],
                i=[0, 0, 0, 0, 1, 1, 2, 2, 3, 3],
                j=[1, 2, 1, 5, 2, 6, 3, 7, 0, 4],
                k=[2, 3, 5, 4, 6, 5, 7, 6, 4, 7],
                color="#2563eb",
                opacity=0.35,
            )
        )
        tank.update_layout(
            scene=dict(
                aspectmode="data",
                xaxis_title="Width (cm)",
                yaxis_title="Breadth (cm)",
                zaxis_title="Height (cm)",
            ),
            height=380,
        )
        st.plotly_chart(tank, width="stretch", key="u1_chart_aquarium3d")

        z = np.linspace(0, cap, 301)
        fig = go.Figure(go.Scatter(x=z, y=w * b + 2 * z * (w + b), name="Area"))
        fig.add_vline(x=300 / (w * b), line_dash="dash")
        fig.add_scatter(x=[h], y=[w * b + 2 * h * (w + b)], mode="markers", name="Selected")
        self.plot(st, fig, "aquarium", "Height", "Glass area")
        st.caption("Dashed line marks minimum feasible height at the chosen width and breadth.")
        st.write(
            f"At these base dimensions, minimum feasible height is {300/(w*b):.4g} cm. Any additional height increases glass area."
        )

    # // Function Name : region
    # // Description   : Explore exact linear feasible polygons for production examples.
    # // Input         : self,st,tv=False
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def region(self, st, tv=False):
        """Explore exact linear feasible polygons for production examples."""
        st.write(
            "Each decision variable represents a production quantity. Resource limits form straight boundaries; the shaded overlap contains feasible continuous decisions, while actual product counts must be integers."
        )
        if tv:
            a, c, r, s, p, q = 1, 1, 200, 648000, 525, 675
            d, e = 2700, 3600
        else:
            a, c, r, s, p, q = 1, 2, 500, 1500, 5, 7
            d, e = 3.5, 5
        st.caption(
            "The objective coefficients are sales per product; each constraint coefficient is resource use per product. The best continuous linear objective occurs at a feasible vertex in these bounded examples."
        )
        st.latex(rf"\max {p}x+{q}y,\quad {a}x+{c}y\leq {r},\quad {d}x+{e}y\leq {s}")
        xmax = min(r / a, s / d)
        ymax = min(r / c, s / e)
        cross = np.linalg.solve([[a, c], [d, e]], [r, s])
        vertices = [(0, 0), (xmax, 0)]
        if min(cross) >= 0:
            vertices.append(tuple(cross))
        vertices.extend([(0, ymax), (0, 0)])
        x = st.slider("Product 1 quantity", 0, int(r), 0, key="u1_rx" + str(tv))
        y = st.slider("Product 2 quantity", 0, int(r), 0, key="u1_ry" + str(tv))
        z = np.linspace(0, r, 301)
        fig = go.Figure()
        vx, vy = zip(*vertices)
        fig.add_scatter(
            x=vx,
            y=vy,
            fill="toself",
            fillcolor="rgba(5,150,105,.18)",
            line=dict(color="#059669"),
            name="Continuous feasible region",
        )
        fig.add_scatter(x=z, y=(r - a * z) / c, name="Constraint 1")
        fig.add_scatter(x=z, y=(s - d * z) / e, name="Constraint 2")
        fig.add_scatter(
            x=[x],
            y=[y],
            mode="markers",
            name="Selected production",
            marker=dict(
                size=12,
                color="#059669" if a * x + c * y <= r and d * x + e * y <= s else "#dc2626",
            ),
        )
        best = max(vertices, key=lambda v: p * v[0] + q * v[1])
        fig.add_scatter(
            x=[best[0]],
            y=[best[1]],
            mode="markers",
            name="Continuous optimum",
            marker=dict(color="#059669", size=14, symbol="diamond"),
        )
        fig.update_yaxes(range=[0, r])
        self.plot(st, fig, "region" + str(tv), "Product 1", "Product 2")
        residuals = [a * x + c * y - r, d * x + e * y - s]
        st.write(
            "Constraint states: "
            + ", ".join(
                "active" if abs(v) < 1e-9 else "inactive" if v < 0 else "violated"
                for v in residuals
            )
        )
        st.metric("Sales", p * x + q * y)
        st.write(f"Resource usage: {a*x+c*y:g} / {r:g}; {d*x+e*y:g} / {s:g}.")
        st.write(
            "Feasible production"
            if max(residuals) <= 0
            else "Infeasible production — at least one resource limit is exceeded."
        )
        best = max(vertices, key=lambda v: p * v[0] + q * v[1])
        st.write(
            f"Continuous optimum: ({best[0]:.4g}, {best[1]:.4g}). Actual product counts are integers."
        )
        best_i = max(
            ((i, int(min((r - a * i) / c, (s - d * i) / e))) for i in range(int(xmax) + 1)),
            key=lambda v: p * v[0] + q * v[1],
        )
        st.write(f"Integer optimum: {best_i}; sales {p*best_i[0]+q*best_i[1]:g}.")

    # // Function Name : extrema
    # // Description   : Plot textbook exercises and exact stationary points.
    # // Input         : self,st
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def extrema(self, st):
        """Plot textbook exercises and exact stationary points."""
        st.write(
            "Unimodal functions have one optimum in the relevant search sense; multimodal functions have multiple local optima. For bounded problems, compare stationary points and endpoints to identify global extrema."
        )
        kind = st.radio(
            "Function", ["Quadratic (1.11)", "Cubic (1.12)", "Projectile (1.4)"], key="u1_ext"
        )
        if kind.startswith("Quadratic"):
            f = lambda x: 3 * x * x + 7 * x + 2
            g = lambda x: 6 * x + 7
            h = lambda x: 6
            lo, hi = -4.0, 4.0
            roots = [-7 / 6]
            formula = "3x^2+7x+2"
        elif kind.startswith("Cubic"):
            f = lambda x: x**3 - 9 * x + 5
            g = lambda x: 3 * x * x - 9
            h = lambda x: 6 * x
            lo, hi = -3.0, 3.0
            roots = [-math.sqrt(3), math.sqrt(3)]
            formula = "x^3-9x+5"
        else:
            f = lambda x: 3 + 14 * x - 5 * x * x
            g = lambda x: 14 - 10 * x
            h = lambda x: -10
            lo, hi = 0.0, (14 + math.sqrt(256)) / 10
            roots = [1.4]
            formula = "3+14x-5x^2"
        st.latex("f(x)=" + formula)
        p = st.slider("Selected point", lo, hi, 0.0, key="u1_extp" + kind)
        z = np.linspace(lo, hi, 301)
        fig = go.Figure(go.Scatter(x=z, y=f(z), name="Objective"))
        candidates = [lo, hi] + roots
        mn = min(candidates, key=f)
        mx = max(candidates, key=f)
        fig.add_scatter(
            x=roots, y=[f(r) for r in roots], mode="markers", name="Stationary points"
        )
        fig.add_scatter(
            x=[mn],
            y=[f(mn)],
            mode="markers",
            name="Global minimum" if not kind.startswith("Projectile") else "Interval minimum",
            marker=dict(color="#059669", size=13, symbol="diamond"),
        )
        fig.add_scatter(
            x=[mx],
            y=[f(mx)],
            mode="markers",
            name=(
                "Displayed interval maximum"
                if kind.startswith("Quadratic")
                else "Global maximum"
            ),
            marker=dict(color="#9333ea", size=13, symbol="diamond"),
        )
        fig.add_scatter(x=[lo, hi], y=[f(lo), f(hi)], mode="markers", name="Endpoints")
        fig.add_scatter(x=[p], y=[f(p)], mode="markers", name="Selected")
        self.plot(st, fig, "extrema")
        st.write(f"f(x)={f(p):.4g}, f′(x)={g(p):.4g}, f″(x)={h(p):.4g}")
        st.caption(
            "The first derivative measures slope and the second measures curvature. At an interior stationary point, positive curvature implies a strict local minimum, negative curvature a strict local maximum; zero curvature is inconclusive."
        )
        candidates = [lo, hi] + roots
        mn = min(candidates, key=f)
        mx = max(candidates, key=f)
        st.write(
            f"On displayed interval: minimum ({mn:.4g}, {f(mn):.4g}); maximum ({mx:.4g}, {f(mx):.4g})."
        )
        st.write(
            "Increasing at selected point."
            if g(p) > 1e-9
            else (
                "Decreasing at selected point."
                if g(p) < -1e-9
                else "Stationary at selected point."
            )
        )
        st.caption(
            "Quadratic and projectile are unimodal; cubic has a local minimum and maximum. Endpoints must also be checked for bounded global optima. The quadratic maximum shown is only for the illustrative interval; on the real line it has no maximum."
        )

    # // Function Name : convexity
    # // Description   : Compare chord inequality and show textbook convex feasible set.
    # // Input         : self,st
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def convexity(self, st):
        """Compare chord inequality and show textbook convex feasible set."""
        st.latex(r"f((1-t)a+tb)\leq(1-t)f(a)+tf(b),\quad 0\leq t\leq1")
        st.latex(r"f((1-t)a+tb)\geq(1-t)f(a)+tf(b)\quad\text{(concave)}")
        st.write(
            "A convex function lies on or below every chord over a convex domain. A concave function reverses the inequality; the cubic example can violate both conditions across its domain."
        )
        kind = st.radio(
            "Function", ["Quadratic (1.11)", "Projectile (1.4)", "Cubic (1.12)"], key="u1_cv"
        )
        f = {
            "Quadratic (1.11)": lambda x: 3 * x * x + 7 * x + 2,
            "Projectile (1.4)": lambda x: 3 + 14 * x - 5 * x * x,
            "Cubic (1.12)": lambda x: x**3 - 9 * x + 5,
        }[kind]
        lo, hi = (0.0, 3.0) if kind.startswith("Projectile") else (-3.0, 3.0)
        a, b = st.slider("Chord endpoints", lo, hi, (lo, hi), key="u1_chord_" + kind)
        t = st.slider("Interpolation weight", 0.0, 1.0, 0.5, key="u1_t")
        overall, interval, derivative, p, value, chord, relation = LearningModels.curvature(
            kind, a, b, t
        )
        st.latex(r"f''=" + derivative)
        st.write(f"Function classification: {overall}.")
        st.write(f"Selected interval [{min(a,b):.4g}, {max(a,b):.4g}]: {interval}.")
        z = np.linspace(lo, hi, 301)
        fig = go.Figure(go.Scatter(x=z, y=f(z), name="Function"))
        fig.add_scatter(x=[a, b], y=[f(a), f(b)], name="Chord")
        fig.add_scatter(
            x=[p], y=[value], mode="markers", name="Function sample", marker=dict(size=10)
        )
        fig.add_scatter(
            x=[p],
            y=[chord],
            mode="markers",
            name="Chord sample",
            marker=dict(size=12, symbol="circle-open"),
        )
        self.plot(
            st,
            fig,
            "chord",
            "t" if kind.startswith("Projectile") else "x",
            "f(t)" if kind.startswith("Projectile") else "f(x)",
        )
        messages = {
            "below": "Function lies below the chord: convex inequality holds at this sample.",
            "above": "Function lies above the chord: concave inequality holds at this sample.",
            "equal": "Function and chord coincide: both non-strict inequalities hold at this sample.",
        }
        st.write(f"Function value {value:.4g}; chord value {chord:.4g}. " + messages[relation])
        st.caption(
            "Curvature is classified using the second derivative over the interval. A single chord sample does not establish global convexity or concavity."
        )
        st.write(
            "Intersecting linear half-planes produces a convex feasible region. The shaded polygon illustrates the permitted decisions, but an objective is needed to identify an optimum."
        )
        z = np.linspace(50, min((3000 - 5 * 50) / 12, (4000 - 14 * 50) / 10), 301)
        upper = np.minimum((3000 - 12 * z) / 5, (4000 - 10 * z) / 14)
        mask = upper >= 50 - 1e-9
        fig = go.Figure(go.Scatter(x=z[mask], y=np.full(mask.sum(), 50), name="Lower bound"))
        fig.add_scatter(x=z[mask], y=upper[mask], fill="tonexty", name="Feasible set")
        self.plot(st, fig, "linearconvex", "x₁", "x₂")

        st.latex(r"\min x_1+x_2,\quad x_1x_2\geq1,\quad x_1,x_2\geq0")
        z = np.linspace(0.2, 5, 301)
        fig = go.Figure(go.Scatter(x=z, y=1 / z, name="Boundary"))
        fig.add_scatter(x=z, y=np.full_like(z, 5), fill="tonexty", name="Feasible within plot")
        fig.add_scatter(x=[1], y=[1], mode="markers", name="Optimum")
        self.plot(st, fig, "hyperbola", "x₁", "x₂")
        st.write(
            "Minimum is 2 at (1,1). The feasible set is convex, although the product itself is not a convex function. Linear constraints alone do not establish convexity of an unspecified objective."
        )
        st.markdown("**Convex set experiment**")
        st.write(
            "A set is convex if every segment joining two of its points stays inside the set. Rotate the second point to see why a hole in the ring creates a counterexample."
        )
        shape = st.radio("Set", ["Filled disk", "Annulus (ring)"], key="u1_set_kind")
        angle = st.slider("Second point angle (degrees)", 0, 360, 180, key="u1_set_angle")
        theta = np.linspace(0, 2 * np.pi, 361)
        end = np.array([np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))])
        start = np.array([1.0, 0.0])
        segment = np.linspace(start, end, 301)
        minimum_radius = math.sqrt(max(0.0, (1 + float(np.dot(start, end))) / 2))
        fig = go.Figure(
            go.Scatter(
                x=np.cos(theta),
                y=np.sin(theta),
                fill="toself",
                fillcolor="rgba(5,150,105,.2)" if shape == "Filled disk" else "rgba(0,0,0,0)",
                name="Outer boundary",
            )
        )
        if shape.startswith("Annulus"):
            fig.add_scatter(
                x=0.5 * np.cos(theta),
                y=0.5 * np.sin(theta),
                name="Excluded interior",
                line=dict(color="#dc2626", dash="dash"),
            )
        fig.add_scatter(
            x=segment[:, 0],
            y=segment[:, 1],
            mode="lines",
            name="Connecting segment",
            line=dict(
                color=(
                    "#dc2626"
                    if shape.startswith("Annulus") and minimum_radius < 0.5 - 1e-9
                    else "#059669"
                ),
                width=4,
            ),
        )
        fig.update_yaxes(scaleanchor="x")
        self.plot(st, fig, "convex_set", "x", "y")
        st.write(
            "Segment enters excluded interior."
            if shape.startswith("Annulus") and minimum_radius < 0.5 - 1e-9
            else "This segment remains in the set."
        )
        st.caption(
            "A disk is convex; a ring is not. One successful segment does not prove convexity."
        )

    # // Function Name : pareto
    # // Description   : Explore approximate readings of textbook Fig. 1.14.
    # // Input         : self,st
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def pareto(self, st):
        """Explore approximate readings of textbook Fig. 1.14."""
        st.write(
            "A Pareto-optimal solution has no feasible alternative that improves at least one objective without worsening any other. The crash box minimizes inverse energy absorption and peak collision force, with four plate thicknesses in [1,3], force ≤174 kN and mass ≤4.2 kg."
        )
        st.write(
            "The front contains non-dominated decisions: improving one objective requires sacrificing another. A point with the same F1 and larger F2 would be dominated."
        )
        st.latex(r"\min (F_1=1/E_{in}, F_2=F_{max})")
        st.caption(
            "Approximate readings from Fig. 1.14, not computed crash responses. The book supplies no response equations or thickness-to-objective data."
        )
        points = np.array(
            [
                [0.46, 0.825],
                [0.48, 0.78],
                [0.51, 0.70],
                [0.55, 0.62],
                [0.60, 0.53],
                [0.65, 0.47],
                [0.70, 0.43],
                [0.78, 0.38],
                [0.86, 0.35],
                [0.95, 0.33],
                [1.05, 0.315],
                [1.12, 0.30],
                [1.22, 0.29],
            ]
        )
        i = st.slider(
            "Select trade-off point from Fig. 1.14",
            0,
            len(points) - 1,
            6,
            key="u1_pareto_point",
        )
        fig = go.Figure(
            go.Scatter(
                x=points[:, 0],
                y=points[:, 1],
                mode="markers",
                name="Approximate Pareto front (Fig. 1.14)",
            )
        )
        fig.add_scatter(
            x=[points[i, 0]],
            y=[points[i, 1]],
            mode="markers",
            name="Selected trade-off",
            marker=dict(size=14, color="#d97706"),
        )
        self.plot(st, fig, "pareto", "F1 (min)", "F2 (min)")
        st.write(
            f"Approximate plotted objectives: {points[i,0]:.3g}, {points[i,1]:.3g}. Moving along the front trades one objective against the other."
        )

    # // Function Name : variables
    # // Description   : Compare variable domains and textbook structural formulations.
    # // Input         : self,st
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def variables(self, st):
        """Compare variable domains and textbook structural formulations."""
        kind = st.radio("Variable type", ["Continuous", "Discrete", "Mixed"], key="u1_var")
        if kind == "Continuous":
            st.write(
                "A continuous cut may take any real value within its physical bounds. The slider samples this interval for display; it does not make the mathematical variable discrete."
            )
            self.box(st)
            return
        if kind == "Discrete":
            st.write(
                "The truss member area must be selected from a catalogue of allowed sizes. Each plotted marker is one permitted choice; intermediate areas are not available even if they would reduce weight."
            )
            areas = [
                1.62,
                1.80,
                1.99,
                2.13,
                2.38,
                2.62,
                2.63,
                2.88,
                2.93,
                3.09,
                3.13,
                3.38,
                3.47,
                3.55,
                3.63,
                3.84,
                3.87,
                3.88,
                4.18,
                4.22,
                4.49,
                4.59,
                4.80,
                4.97,
                5.12,
                5.74,
                7.22,
                7.97,
                11.50,
                13.50,
                13.90,
                14.20,
                15.50,
                16.00,
                16.90,
                18.80,
                19.90,
                22.00,
                22.90,
                26.50,
                30.00,
                33.50,
            ]
            a = st.select_slider("Allowed truss area", options=areas, key="u1_area")
            st.latex(r"W=\sum_i\rho A_i l_i")
            # Fig. 1.15: two equal bays, six joints, ten members; no assumed member length.
            joints = [(0, 0), (0, 1), (1, 0), (1, 1), (2, 0), (2, 1)]
            members = [
                (0, 2),
                (2, 4),
                (1, 3),
                (3, 5),
                (2, 3),
                (4, 5),
                (0, 3),
                (1, 2),
                (2, 5),
                (3, 4),
            ]
            xx, yy = [], []
            for first, second in members:
                xx.extend([joints[first][0], joints[second][0], None])
                yy.extend([joints[first][1], joints[second][1], None])
            truss = go.Figure(go.Scatter(x=xx, y=yy, mode="lines", name="Ten members"))
            truss.add_scatter(
                x=[j[0] for j in joints],
                y=[j[1] for j in joints],
                mode="markers",
                name="Joints",
            )
            truss.add_scatter(
                x=[0, 0],
                y=[0, 1],
                mode="markers",
                marker=dict(symbol="square-open", size=15),
                name="Supports",
            )
            for x in (1, 2):
                truss.add_annotation(
                    x=x, y=1, ax=0, ay=25, text="P₂", showarrow=True, arrowhead=2
                )
                truss.add_annotation(
                    x=x, y=0, ax=0, ay=-25, text="P₁", showarrow=True, arrowhead=2
                )
            truss.update_yaxes(scaleanchor="x", range=[-0.35, 1.35])
            st.caption(
                "Ten-bar truss geometry, normalized by the bay length a; no structural analysis is assumed."
            )
            self.plot(st, truss, "truss_geometry", "x / a", "y / a")
            st.caption("Additional view: permitted cross-sectional areas from the catalogue.")
            fig = go.Figure(
                go.Scatter(
                    x=areas,
                    y=np.arange(1, len(areas) + 1),
                    mode="markers",
                    name="Catalogue choices",
                )
            )
            fig.add_scatter(
                x=[a],
                y=[areas.index(a) + 1],
                mode="markers",
                name="Selected",
                marker=dict(size=14, color="#d97706"),
            )
            self.plot(st, fig, "discrete", "Area", "Catalogue index")
            st.caption(
                "Section 1.4.4: only the listed areas are allowed. No member length or weight is assumed. Stress and displacement limits are ±25 ksi and ±2 in; full structural analysis is not implemented."
            )
            return
        st.write(
            "The beam combines integer width with continuous depth and reinforcement area. The cost formula adds reinforcement and concrete costs; both residuals must be nonpositive for feasibility."
        )
        b = st.slider("Integer width", 28, 40, 34, key="u1_mb")
        h = st.slider("Continuous depth", 5.0, 10.0, 9.0, key="u1_mh")
        a = st.slider("Continuous area", 0.2, 15.0, 8.0, key="u1_ma")
        cost, g1, g2 = LearningModels.beam(b, h, a)
        st.latex(r"f=29.4A+0.6bh,\quad g_1=b/h-4,\quad g_2=180+7.375A^2/h-Ab")
        st.metric("Cost", f"{cost:.4g}")
        st.write(
            f"g₁={g1:.4g}, g₂={g2:.4g}: " + ("feasible" if max(g1, g2) <= 0 else "infeasible")
        )
        section = go.Figure(
            go.Scatter(
                x=[0, b, b, 0, 0],
                y=[0, 0, h, h, 0],
                mode="lines",
                fill="toself",
                name="Concrete section",
            )
        )
        section.add_annotation(x=b / 2, y=h / 2, text=f"Aₛ = {a:g} in²", showarrow=False)
        section.update_yaxes(scaleanchor="x")
        st.caption(
            "Beam cross-section with the chosen width and modeled effective depth (Fig. 1.16). Reinforcement layout is not inferred."
        )
        self.plot(st, section, "beam_section", "Width (in)", "Effective depth (in)")
        st.caption(
            "Additional view: feasible cost for combinations of catalogue width and reinforcement area."
        )
        z = np.linspace(0.2, 15, 301)
        fig = go.Figure()
        for width in range(28, 41):
            valid = (width / h <= 4) & (180 + 7.375 * z * z / h - z * width <= 0)
            fig.add_scatter(
                x=z, y=np.where(valid, 29.4 * z + 0.6 * width * h, np.nan), name=f"b={width}"
            )
        st.caption(
            "Each colored curve is a different allowed width at the selected depth. Missing portions fail at least one constraint, so only visible portions are feasible in this slice."
        )
        self.plot(st, fig, "mixed", "Area", "Feasible cost")
        st.caption(
            "Each curve corresponds to an integer width. Educational model only, not structural design verification."
        )

    # // Function Name : tsp
    # // Description   : Explore schematic tours from Table 1.2 and counts from Exercise 1.15.
    # // Input         : self,st
    # // Output        : None (renders UI)
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def tsp(self, st):
        """Explore schematic tours from Table 1.2 and counts from Exercise 1.15."""
        st.write(
            "A TSP tour starts at home, visits each other city exactly once and returns home. The objective is minimum total distance; reversing a tour counts as the same route only in the symmetric case."
        )
        count = st.number_input("Cities for combinatorial count", 2, 100, 50, key="u1_count")
        symmetric = st.checkbox("Reverse tours equivalent", True, key="u1_sym")
        st.metric("Possible tours", f"{LearningModels.tours(count,symmetric):,}")
        st.caption(
            "Table 1.2: schematic tours for 2–4 cities. Exercise 1.15: directed tour counts. Coordinates are schematic, not measured distances."
        )
        n = st.slider("Cities in Table 1.2", 2, 4, 4, key="u1_table_cities")
        routes = [
            (0,) + p
            for p in itertools.permutations(range(1, n))
            if n == 2 or not symmetric or p[0] < p[-1]
        ]
        idx = (
            st.slider("Tour number", 1, len(routes), 1, key="u1_table_tour")
            if len(routes) > 1
            else 1
        )
        theta = np.arange(n) * 2 * np.pi / n
        points = np.column_stack((np.cos(theta), np.sin(theta)))
        route = list(routes[idx - 1]) + [0]
        coords = points[route]
        fig = go.Figure(
            go.Scatter(
                x=coords[:, 0],
                y=coords[:, 1],
                mode="lines+markers+text",
                text=[str(i + 1) for i in route],
                textposition="top center",
                name="Closed tour",
            )
        )
        fig.update_yaxes(scaleanchor="x", scaleratio=1)
        self.plot(st, fig, "tsp", "Schematic x", "Schematic y")
        st.write(f"Tour {idx} of {len(routes)}: " + " → ".join(str(i + 1) for i in route))
        counts = [2, 3, 4, 5, 50, 55, 100]
        st.table(
            [
                {"Cities": k, "Possible tours": str(LearningModels.tours(k, symmetric))}
                for k in counts
            ]
        )
        st.caption(
            "Each city is visited once before returning home. No shortest-distance claim is made without a distance matrix."
        )
