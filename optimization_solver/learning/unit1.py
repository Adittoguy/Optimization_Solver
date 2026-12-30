"""Chapter 1 topic registry and initial interactive learning lab."""

from .labs import VisualLabs, LearningModels
import numpy as np
import plotly.graph_objects as go


class UnitOneLab:
    """Present textbook-aligned topics and a bounded introductory demonstration."""

    TOPICS = {
        "Optimization Basics": "Introduction",
        "Problem Formulation": "1.1",
        "Feasible Regions": "1.1",
        "Local & Global Optima": "1.2",
        "Convexity": "1.3 / 1.4.1",
        "Continuous, Discrete & Mixed Variables": "1.4.3–1.4.5",
        "Multi-objective & Pareto Fronts": "1.4.2",
        "Combinatorial Problems": "1.4.6",
        "Practice Exercises": "Chapter 1 exercises",
    }

    EXPLANATIONS = {
        "Optimization Basics": "Optimization means choosing the best admissible decision, such as minimum cost or maximum efficiency. A mathematical model connects the decision to a measurable objective.",
        "Problem Formulation": "Translate a real problem into variables, an objective and restrictions before choosing a numerical method. A model is useful only if its assumptions and resulting solution are validated.",
        "Feasible Regions": "The search space contains candidate decisions within their bounds; the feasible region contains only those satisfying every restriction. A feasible solution is not necessarily optimal.",
        "Local & Global Optima": "A local optimum is best in a neighborhood, whereas a global optimum is best across the entire feasible domain. Multiple local optima make the search more challenging.",
        "Convexity": "Convexity describes the shape of a function or feasible set. Convex minimization is useful because a local minimum is also global, provided the feasible set is convex.",
        "Continuous, Discrete & Mixed Variables": "The allowed values of decision variables determine the problem class. Continuous variables range over real intervals, discrete variables take specified values, and mixed problems combine both.",
        "Multi-objective & Pareto Fronts": "A single-objective problem optimizes one measure, even if it has many variables. Multiple conflicting objectives require trade-offs rather than a single universally best decision.",
        "Combinatorial Problems": "These problems select or arrange objects from a finite collection. The number of possible arrangements can grow rapidly, making exhaustive search impractical.",
        "Practice Exercises": "Use the chapter exercises to connect definitions, formulas and visual behavior. Try an answer before reading the feedback, then experiment with the related graph.",
    }

    # //////////////////////////////////////////////////////////////
    # // Function Name : figure
    # // Description   : Construct a bounded illustrative quadratic plot.
    # // Input         : self, center, point
    # // Output        : Plotly figure
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    # //////////////////////////////////////////////////////////////
    def figure(self, center, point):
        """Plot a quadratic, its minimum and the selected point."""
        x = np.linspace(-5, 5, 301)
        fig = go.Figure()
        fig.add_scatter(x=x, y=(x - center) ** 2, name="Objective")
        fig.add_scatter(x=[center], y=[0], mode="markers", name="Minimum")
        fig.add_scatter(
            x=[point], y=[(point - center) ** 2], mode="markers", name="Selected point"
        )
        fig.update_layout(xaxis_title="x", yaxis_title="f(x)", height=380)
        return fig

    # //////////////////////////////////////////////////////////////
    # // Function Name : render
    # // Description   : Display topic navigation and introductory demonstration.
    # // Input         : self, st
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    # //////////////////////////////////////////////////////////////
    def render(self, st):
        """Render only the selected learning topic."""
        st.title("Introduction to Optimization")
        st.caption("A. J. Kulkarni, Optimization Methods and Algorithms (2025), Chapter 1")
        st.caption(
            "Use Units 2–5 for numerical question solving; this unit covers modeling and foundational concepts."
        )
        workspace = st.radio(
            "Workspace",
            ("Learn the Methods", "Examples & Exercises"),
            horizontal=True,
            key="u1_workspace",
        )
        topic = (
            "Practice Exercises"
            if workspace == "Examples & Exercises"
            else st.selectbox(
                "Topic",
                [name for name in self.TOPICS if name != "Practice Exercises"],
                key="u1_topic",
            )
        )
        st.subheader(topic)
        st.caption("Reference: " + self.TOPICS[topic])
        st.info(self.EXPLANATIONS[topic])
        labs = VisualLabs()
        if topic == "Problem Formulation":
            st.latex(
                r"\min/\max f(x),\quad g_j(x)\leq0,\quad h_j(x)=0,\quad l_i\leq x_i\leq u_i"
            )
            st.write(
                "Decision variables are choices; the objective measures quality; constraints restrict admissible choices. Identify the problem, formulate it, select a method, validate the result."
            )
            st.markdown(
                "**Reading the notation:** $x_i$ is a decision variable; $l_i$ and $u_i$ are its bounds. The objective ranks candidates, while inequality and equality constraints decide which candidates are allowed. Maximizing $f$ is equivalent to minimizing $-f$."
            )
            with st.expander("Choose a solution method"):
                st.table(
                    [
                        {
                            "Problem class": "Bounded single-variable, unimodal",
                            "Workspace": "Single Variable Optimization Methods",
                            "Method family": "Interval reduction; derivative methods if a valid slope bracket exists",
                        },
                        {
                            "Problem class": "Unconstrained differentiable polynomial with initial point",
                            "Workspace": "Gradient-Based Methods for Nonlinear Problems",
                            "Method family": "Steepest descent or conjugate gradient, subject to line-search conditions",
                        },
                        {
                            "Problem class": "Two-variable constrained problem",
                            "Workspace": "Graphical Optimization",
                            "Method family": "Graphical candidate evaluation; nonlinear global optimality may remain unverified",
                        },
                        {
                            "Problem class": "Linear model with nonnegative decision variables",
                            "Workspace": "Linear Programming Methods",
                            "Method family": "Simplex; graphical alternative for two variables",
                        },
                        {
                            "Problem class": "Discrete, combinatorial or multiple objectives",
                            "Workspace": "Introduction to Optimization",
                            "Method family": "Model classification and examples; no general-purpose solver for these classes",
                        },
                    ]
                )
                st.caption(
                    "Classify the problem first, then enter the mathematical model in the matching numerical workspace."
                )
            labs.box(st)
            labs.aquarium(st)
            return
        if topic == "Feasible Regions":
            st.write(
                "A feasible point satisfies every constraint and bound. Inequalities are active at zero, inactive below zero, violated above zero. Equality is satisfied at zero; a nonzero equality residual violates the constraint."
            )
            labs.region(st)
            x = st.slider("Equality example: x", 0.0, 5.0, 2.0, key="u1_eqx")
            y = st.slider("Equality example: y", 0.0, 5.0, 3.0, key="u1_eqy")
            st.latex(r"h(x,y)=x+y-5=0")
            fig = go.Figure(go.Scatter(x=[0, 5], y=[5, 0], name="Feasible equality line"))
            fig.add_scatter(x=[x], y=[y], mode="markers", name="Selected")
            labs.plot(st, fig, "equality", "x", "y")
            st.caption(
                "Move either coordinate: only points on the line satisfy the equality. The residual x + y − 5 measures departure from that line; either sign is a violation when nonzero."
            )
            st.write("Satisfied" if abs(x + y - 5) < 1e-9 else "Violated")
            return
        if topic == "Local & Global Optima":
            labs.extrema(st)
            return
        if topic == "Convexity":
            labs.convexity(st)
            return
        if topic == "Continuous, Discrete & Mixed Variables":
            labs.variables(st)
            return
        if topic == "Multi-objective & Pareto Fronts":
            labs.pareto(st)
            return
        if topic == "Combinatorial Problems":
            labs.tsp(st)
            return
        if topic == "Practice Exercises":
            self.practice(st, labs)
            return
        st.write(
            "Optimization workflow: identify and understand → formulate → select solution method → validate. Examples include minimizing travel time, maximizing efficiency and reducing production cost."
        )
        st.write(
            "Optimization seeks the best feasible decision according to an objective function."
        )
        st.caption(
            "Explore the objective and stationary point using exercises 1.11, 1.12 and 1.4."
        )
        labs.extrema(st)

    # // Function Name : practice
    # // Description   : Render chapter exercises and formative feedback.
    # // Input         : self, st, labs
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def practice(self, st, labs):
        """Provide paraphrased textbook exercises and interactive answers."""
        questions = [
            ("1.1.1 Unimodal means several local optima?", False),
            ("1.1.2 Multimodal means multiple local optima?", True),
            ("1.1.3 Negating objective converts maximization to minimization?", True),
            ("1.1.4 Every convex function has a unique global optimum?", False),
            ("1.1.5 Mixed variables combine discrete and continuous?", True),
            ("1.7 Feasibility requires all constraints?", True),
            (
                "1.8 Zero first derivative and negative second derivative imply a strict local maximum (interior)?",
                True,
            ),
            ("1.9 Global optimum is merely best in a neighborhood?", False),
            ("1.10 Any real value in an interval is continuous?", True),
        ]
        feedback = [
            "A unimodal objective has one optimum in the sense considered; several local optima characterize multimodality.",
            "Several local peaks or valleys make a function multimodal. Compare the cubic and quadratic in the function explorer.",
            "Negation reverses the ordering of objective values without changing the feasible set.",
            "Convexity alone permits multiple minimizers, for example a constant function. Strict convexity gives at most one minimizer on a convex domain.",
            "A mixed problem includes both real-valued and discrete choices, as in the concrete beam example.",
            "Every constraint and variable bound must hold simultaneously. One violation is enough to make a candidate infeasible.",
            "At an interior stationary point, negative second derivative implies a strict local maximum; positive implies a strict local minimum.",
            "A neighborhood defines a local optimum. A global optimum must be best over the entire feasible region.",
            "A continuous variable may take any real value in its permitted interval, not just listed or integer values.",
        ]
        for i, (q, answer) in enumerate(questions):
            choice = st.radio(
                q, ["Choose", "True", "False"], key=f"u1_quiz{i}", horizontal=True
            )
            if choice != "Choose":
                if (choice == "True") == answer:
                    st.success("Correct")
                else:
                    st.error("Incorrect — correct answer: " + str(answer))
                st.caption(feedback[i])
        exercise = st.selectbox(
            "Visual exercise",
            [
                "1.2 Convex shapes",
                "1.3 / 1.15 Tour counts",
                "1.4 / 1.11 / 1.12 Functions",
                "1.5 Cylinder",
                "1.6 Truck profit",
                "1.13 Dumping box",
                "1.14 TV production",
            ],
            key="u1_exercise",
        )
        if exercise.startswith("1.2"):
            labs.convexity(st)
            st.write(
                "Filled triangle: convex. Hollow rectangle: non-convex. A curve as a set need not be convex."
            )
        elif exercise.startswith("1.3"):
            labs.tsp(st)
        elif exercise.startswith("1.4"):
            labs.extrema(st)
        elif exercise.startswith("1.5"):
            st.write(
                "The objective is to minimize surface area while meeting a minimum volume and dimensional limits. The volume surface shows why no allowed radius and height can reach the required 500 cm³."
            )
            st.latex(
                r"\min S=2\pi r^2+2\pi rh,\quad \pi r^2h\geq500,\quad 0<r\leq2.5,\quad 0<h\leq20"
            )
            r = st.slider("Radius", 0.0, 2.5, 2.5, key="u1_cyr")
            h = st.slider("Height", 0.0, 20.0, 20.0, key="u1_cyh")
            st.metric("Volume", f"{np.pi*r*r*h:.4g}")
            st.metric("Closed surface area", f"{2*np.pi*r*(r+h):.4g}")
            st.warning(
                "Infeasible as printed: maximum volume is 125π ≈ 392.7 cm³, below 500 cm³. Closed cylinder assumed for surface area."
            )
            theta = np.linspace(0, 2 * np.pi, 80)
            theta_grid, height_grid = np.meshgrid(theta, [0.0, h])
            container = go.Figure(
                go.Surface(
                    x=r * np.cos(theta_grid),
                    y=r * np.sin(theta_grid),
                    z=height_grid,
                    showscale=False,
                    name="Container wall",
                )
            )
            for level in (0.0, h):
                container.add_scatter3d(
                    x=r * np.cos(theta),
                    y=r * np.sin(theta),
                    z=np.full_like(theta, level),
                    mode="lines",
                    name="Circular rim",
                    showlegend=False,
                )
            container.update_layout(
                scene=dict(
                    aspectmode="data",
                    xaxis_title="x (cm)",
                    yaxis_title="y (cm)",
                    zaxis_title="Height (cm)",
                )
            )
            st.caption(f"Container geometry (Fig. 1.19): diameter {2*r:g} cm, height {h:g} cm.")
            st.plotly_chart(container, width="stretch", key="u1_container_geometry")
            st.caption("Additional views: volume and surface area over the allowed dimensions.")
            rr, hh = np.meshgrid(np.linspace(0, 2.5, 40), np.linspace(0, 20, 40))
            fig = go.Figure(go.Surface(x=rr, y=hh, z=np.pi * rr**2 * hh))
            fig.update_layout(
                scene=dict(xaxis_title="Radius", yaxis_title="Height", zaxis_title="Volume")
            )
            st.plotly_chart(fig, width="stretch", key="u1_cylinder")
            area = go.Figure(
                go.Surface(x=rr, y=hh, z=2 * np.pi * rr * (rr + hh), name="Surface area")
            )
            area.update_layout(
                scene=dict(
                    xaxis_title="Radius", yaxis_title="Height", zaxis_title="Surface area"
                )
            )
            st.plotly_chart(area, width="stretch", key="u1_cylinder_area")
        elif exercise.startswith("1.6"):
            st.write(
                "Mileage, maintenance cost and carrying capacity can all affect profit; actual profit requires a cost/revenue model."
            )
        elif exercise.startswith("1.13"):
            st.write(
                "Express length as 2w − 5 and height as w − 2, then multiply by width. The curve shows volume increasing as the box grows; positive dimensions require w > 2.5."
            )
            w = st.slider("Width (ft)", 2.6, 15.0, 5.0, key="u1_dump")
            z = np.linspace(2.5, 15, 301)
            st.latex(r"V=w(2w-5)(w-2)")
            labs.curve(st, z, z * (2 * z - 5) * (z - 2), w, w * (2 * w - 5) * (w - 2), "dump")
            st.write("Physical width > 2.5 ft. No finite maximum without an upper bound.")
        else:
            labs.region(st, tv=True)
