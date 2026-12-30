"""Graphical optimization workspace for Chapter 4."""

from ..lp_integration import LPIntegration
from ..linear_programming import SimplexSolver
from ..question_assistant import AssistantPanel
from ..workspace_ui import WorkspaceUI
from ..recommendation import MethodIntent
from ..worked_steps import WorkedSteps
from ..ui_components import display_frame
import numpy as np
import pandas as pd
from ..number_formatter import format_value
import plotly.graph_objects as go
import sympy as sp
from ..constrained import ConstrainedProblem, GraphicalSolver
from .graph_workspace import GraphWorkspace

EXAMPLES = {
    "Example 4.1": ("min", "x1+3*x2", "x1+4*x2>=48\n5*x1+x2>=50\nx1,x2>=0"),
    "Example 4.2": ("min", "3*x1+6*x2", "-3*x1+3*x2<=2\n4*x1+2*x2<=4\n-x1+3*x2>=1"),
    "Section 4.2.1 (printed)": ("max", "4*x1*x2", "x1+x2>=20\nx1-x2<=10\n0<=x1,x2<=20"),
    "Infeasible demonstration (corrected)": (
        "max",
        "4*x1*x2",
        "x1+x2>=20\nx1+x2<=10\n0<=x1,x2<=20",
    ),
    "Section 4.2.2": ("max", "x1+3*x2", "x1+4*x2>=48\n5*x1+x2>=50\nx1,x2>=0"),
    "Section 4.3": ("max", "0.5*x1+x2", "x1+2*x2<=14\n6*x1-x2>=16\nx1-x2<=2\nx1,x2>=0"),
    "Exercise 4.1 (continuous relaxation)": (
        "max",
        "30*x1+40*x2",
        "20*x1+30*x2<=3900\n15*x1+30*x2<=3300\nx1,x2>=0",
    ),
    "Exercise 4.8": ("max", "5*x1+10*x2", "x1+2*x2<=120\nx1+x2>=60\nx1-2*x2>=0\nx1,x2>=0"),
    "Exercise 4.9": (
        "max",
        "1170*x1+1110*x2",
        "9*x1+5*x2>=500\n7*x1+9*x2>=300\n5*x1+3*x2<=1500\n7*x1+9*x2<=1900\n2*x1+4*x2<=1000\nx1,x2>=0",
    ),
    "Exercise 4.10": ("max", "x1+3*x2", "x1+4*x2>=48\n5*x1+x2<=50\nx1,x2>=0"),
    "Exercise 4.2": ("max", "4*x1+3*x2", "x1+2*x2<=30\n3*x1+x2<=45\nx1,x2>=0"),
    "Exercise 4.3": ("min", "(x1-4)**2+(x2-2)**2", "x1+2*x2<=10\n0<=x1<=3\nx2>=0"),
    "Exercise 4.4": ("max", "-x1+2*x2", "-x1**2+6*x1+3*x2<=27\n18*x1-x2**2>=180\nx1,x2>=0"),
    "Exercise 4.5": ("max", "4*x1*x2", "x1+x2<=20\nx2-x1<=10\nx1,x2>=0"),
}

LESSONS = {
    "Graphical solution procedure": (
        "Example 4.1",
        "§4.1 — Plot all constraints and identify their common feasible region. Evaluate the linear objective at feasible corner points. Here the minimum is 38 at (8, 10).",
    ),
    "Feasible regions and corner points": (
        "Example 4.2",
        "§4.1 — A feasible point satisfies every constraint. Intersect the boundaries, retain feasible intersections and evaluate the objective. The exact minimum is −0.5 at (−0.5, 1/6).",
    ),
    "Infeasible problems": (
        "Infeasible demonstration (corrected)",
        "§4.2.1 — Conflicting constraints leave no feasible point. The printed example actually admits (20, 20); this explicitly corrected demonstration requires the sum to be both at least 20 and at most 10.",
    ),
    "Unbounded solutions": (
        "Section 4.2.2",
        "§4.2.2 — A feasible region may be unbounded without the objective being unbounded. In this maximization example, increasing x₁ indefinitely with x₂=50 increases the objective without limit.",
    ),
    "Multiple optimal solutions": (
        "Section 4.3",
        "§4.3 — The objective is constant at 7 along the feasible part of x₁+2x₂=14. The parallel constraint is Equation 4.18, not 4.19.",
    ),
    "Redundant constraints": (
        "Exercise 4.9",
        "Exercise 4.9 — A constraint is redundant if removing it leaves the feasible region unchanged. Test whether the remaining constraints imply the removed inequality.",
    ),
    "Nonlinear objectives": (
        "Exercise 4.5",
        "Exercise 4.5 — Corner evaluation alone is insufficient for nonlinear objectives. On x₁+x₂=20, the objective 4x₁(20−x₁) is maximized at x₁=10, giving 400 at (10,10).",
    ),
}


class UnitFourLab:
    """Render graphical results without mutating transient widget state."""

    # // Function Name : figure
    # // Description   : Plot sampled feasible area, boundaries and objective contours.
    # // Input         : self, problem, result, extent
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def figure(self, problem, result, extent):
        """Plot sampled feasible area, boundaries and objective contours."""
        a = np.linspace(-extent, extent, 241)
        X, Y = np.meshgrid(a, a)
        mask = np.ones(X.shape, dtype=bool)
        fig = go.Figure()
        for c in problem.constraints:
            z = np.broadcast_to(
                np.asarray(
                    sp.lambdify(problem.variables, c.expression, "numpy")(X, Y), dtype=float
                ),
                X.shape,
            )
            mask &= np.abs(z) <= 1e-7 if c.equality else z <= 1e-7
            if z.min() < 0 < z.max():
                fig.add_trace(
                    go.Contour(
                        x=a,
                        y=a,
                        z=z,
                        contours=dict(start=0, end=0, size=1, coloring="lines"),
                        showscale=False,
                        name=c.source,
                        showlegend=True,
                        hoverinfo="skip",
                    )
                )
        fig.add_trace(
            go.Contour(
                x=a,
                y=a,
                z=mask.astype(float),
                contours=dict(start=0.5, end=1, size=0.5, coloring="fill"),
                colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,150,130,.3)"]],
                showscale=False,
                hoverinfo="skip",
                name="Sampled feasible region",
                opacity=0.45,
            )
        )
        z = np.broadcast_to(
            np.asarray(
                sp.lambdify(problem.variables, problem.objective, "numpy")(X, Y), dtype=float
            ),
            X.shape,
        )
        fig.add_trace(
            go.Contour(
                x=a,
                y=a,
                z=z,
                contours=dict(coloring="lines"),
                opacity=0.35,
                showscale=False,
                name="Objective contours",
            )
        )
        points = [r["point"] for r in result.candidates if r["feasible"]]
        if points:
            fig.add_scatter(
                x=[p[0] for p in points],
                y=[p[1] for p in points],
                mode="markers",
                name="Feasible candidates",
            )
        if result.point:
            fig.add_scatter(
                x=[result.point[0]],
                y=[result.point[1]],
                mode="markers",
                marker=dict(size=12),
                name="Best point",
            )
        fig.update_layout(
            xaxis_title=str(problem.variables[0]),
            yaxis_title=str(problem.variables[1]),
            yaxis_scaleanchor="x",
        )
        return fig

    # // Function Name : render
    # // Description   : Provide textbook examples and explicit mathematical input.
    # // Input         : self, st
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def render(self, st):
        """Provide textbook examples and explicit mathematical input."""
        st.title("Graphical Optimization")
        st.caption("A. J. Kulkarni, Optimization Methods and Algorithms (2025), Chapter 4")
        workspace = st.radio(
            "Workspace", WorkspaceUI.WORKSPACES, key="u4_workspace", horizontal=True
        )
        if workspace == "Learn the Methods":
            self.learn(st)
            return
        if workspace == "Examples & Exercises":
            self.practice(st)
            return
        example = st.sidebar.selectbox("Example library", list(EXAMPLES), key="u4_example")
        if example not in EXAMPLES:
            return
        goal, obj, cons = EXAMPLES[example]
        if st.sidebar.button("Load Example", key="u4_load_example"):
            for key in (
                "u4_" + example + "_goal",
                "u4_" + example + "_objective",
                "u4_" + example + "_constraints",
                "u4_q_" + example,
            ):
                st.session_state.pop(key, None)
            st.session_state.pop("u4_solved_signature", None)
        routed = st.session_state.pop("u4_routed_question", None)
        if routed is not None:
            st.session_state["u4_q_" + example] = routed
        st.subheader("Problem input")
        if "u4_mode" not in st.session_state:
            st.session_state["u4_mode"] = "Structured input"
        mode = st.radio(
            "Input mode",
            ["Natural language", "Structured input"],
            index=None,
            key="u4_mode",
            horizontal=True,
        )
        if mode == "Natural language":
            question = st.text_area(
                "Optimization question",
                value=None if routed is not None else WorkspaceUI.question(goal, obj, cons),
                key="u4_q_" + example,
                height=150,
            )
            original_question = AssistantPanel.source(st, question, 4)
            question, _ai_suggestions = AssistantPanel.render(st, question, 4, "u4_ai")
        else:
            original_question = None
            goal, obj, cons = WorkspaceUI.equation_fields(st, goal, obj, cons, "u4_" + example)
            question = WorkspaceUI.question(goal, obj, cons)
        try:
            mathematical, _ = MethodIntent.strip_instruction(question, 4)
            p = ConstrainedProblem.from_question(mathematical)
            intent = original_question if original_question is not None else question
            available = [
                row
                for row in LPIntegration.recommendations(p, unit=4, original_question=intent)
                if row["Applicability"] in ("Recommended", "Applicable", "Conditional")
            ]
            explicit = MethodIntent.requested(intent, 4)
            ranked = WorkspaceUI.recommendations(st, available, (explicit,) if explicit else ())
            if explicit and explicit not in ranked:
                st.warning("Requested method is not eligible for these constraints.")
            if not ranked:
                return
        except (ValueError, ArithmeticError) as exc:
            st.info(str(exc))
            return
        method = st.selectbox("Method to solve", ranked, key="u4_method_" + repr(ranked))
        signature = (question, method)
        if st.button("Solve optimization problem", key="u4_solve", type="primary"):
            try:
                r = GraphicalSolver().solve(p)
                simplex = (
                    SimplexSolver().solve(LPIntegration.convert(p))
                    if method == "Simplex"
                    else None
                )
                st.session_state["u4_geo_model"] = (p, r)
                st.session_state["u4_solved_signature"] = signature
                st.session_state["u4_simplex"] = simplex
                st.session_state["u4_geo_generation"] = (
                    st.session_state.get("u4_geo_generation", 0) + 1
                )
            except Exception as exc:
                st.error(str(exc))
                return
        if st.session_state.get("u4_solved_signature") != signature:
            return
        p, r = st.session_state["u4_geo_model"]
        simplex = st.session_state.get("u4_simplex")
        cols = st.columns(3)
        point = r.point if simplex is None else simplex["point"]
        if point is not None:
            point = tuple(point)
        value = r.value if simplex is None else simplex["objective"]
        status = r.status if simplex is None else simplex["status"]
        cols[0].metric("Estimated decision variables", format_value(point))
        cols[1].metric("Objective value", format_value(value))
        cols[2].metric("Status", status.capitalize())
        st.caption(
            r.message
            if simplex is None
            else "Simplex result; graphical evaluation independently checks the model."
        )
        analysis, iterations, graphs, downloads = st.tabs(
            ["Analysis", "Iterations", "Graphs", "Downloads"]
        )
        with analysis:
            st.latex("f=" + sp.latex(p.objective))
            for constraint in p.constraints:
                st.write(constraint.source)
            if simplex is not None:
                rows, agree = LPIntegration.compare(LPIntegration.convert(p), simplex, r)
                st.dataframe(display_frame(pd.DataFrame(rows)), hide_index=True)
                if not agree:
                    st.warning("Methods did not establish matching results.")
            elif len(p.variables) == 2 and st.button("Compare with Simplex", key="u4_compare"):
                try:
                    rows, agree = LPIntegration.compare(LPIntegration.convert(p), graphical=r)
                    st.dataframe(display_frame(pd.DataFrame(rows)), hide_index=True)
                    if not agree:
                        st.warning("Methods did not establish matching results.")
                    else:
                        st.caption(
                            "Methods agree on status and optimal objective where applicable."
                        )
                except ValueError as exc:
                    st.info(str(exc))
        with iterations:
            if simplex is not None:
                WorkedSteps.simplex(st, simplex["history"])
                WorkedSteps.tableau_history(st, simplex["history"], key="u4_tableau_history")
            else:
                WorkedSteps.graphical(st, p, r)
            st.subheader("Candidate table")
            st.dataframe(display_frame(pd.DataFrame(r.candidates)), hide_index=True)
        with graphs:
            GraphWorkspace().render(
                st, p, r, "u4_geo_" + str(st.session_state.get("u4_geo_generation", 0))
            )
        with downloads:
            st.download_button(
                "Download candidate CSV",
                pd.DataFrame(r.candidates).to_csv(index=False),
                file_name="graphical_candidates.csv",
                key="u4_download",
            )
        if (
            p.linear()
            and example == "Exercise 4.9"
            and r.status in ("optimal", "multiple", "unbounded")
        ):
            rows = []
            for i, c in enumerate(p.constraints):
                if c.equality:
                    continue
                reduced = ConstrainedProblem(
                    "max", c.expression, p.variables, p.constraints[:i] + p.constraints[i + 1 :]
                )
                check = GraphicalSolver().solve(reduced)
                verdict = (
                    ("Redundant" if check.value <= 1e-7 else "Not redundant")
                    if check.status in ("optimal", "multiple")
                    else ("Not redundant" if check.status == "unbounded" else "Undetermined")
                )
                rows.append(
                    {
                        "Constraint": c.source,
                        "Maximum residual without constraint": check.value,
                        "Classification": verdict,
                    }
                )
            st.subheader("Redundant constraints")
            st.caption(
                "Each constraint is removed individually; a nonpositive maximum residual means the remaining constraints imply it."
            )
            st.dataframe(pd.DataFrame(rows))

    # // Function Name : learn
    # // Description   : Explain Chapter 4 concepts using interactive worked models.
    # // Input         : self, st
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def learn(self, st):
        """Show a reference-based lesson and its graphical workspace."""
        topic = st.selectbox("Topic", list(LESSONS), key="u4_lesson")
        example, explanation = LESSONS[topic]
        st.subheader(topic)
        st.markdown(explanation)
        self.worked(st, example, "u4_learn_" + str(list(LESSONS).index(topic)))

    # // Function Name : practice
    # // Description   : Provide independent worked examples and exercises.
    # // Input         : self, st
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def practice(self, st):
        """Select a reference problem without changing solver state."""
        example = st.selectbox(
            "Example or exercise",
            list(EXAMPLES) + ["Exercise 4.6 — True or false", "Exercise 4.7 — Regions"],
            key="u4_practice",
        )
        if example == "Exercise 4.6 — True or false":
            questions = (
                (
                    "An optimum can be found at a corner point of the feasible region.",
                    False,
                    "Not in general: nonlinear objectives may attain interior optima. For a bounded linear polytope an optimal vertex exists.",
                ),
                (
                    "An objective coinciding with a constraint may yield infinitely many optima.",
                    True,
                    "If an entire feasible segment is optimal, every point on it is optimal.",
                ),
                (
                    "Conflicting constraints result in no feasible region.",
                    True,
                    "No point satisfies every constraint.",
                ),
                (
                    "Graphical optimization is generally suitable for two variables.",
                    True,
                    "Two variables can be displayed directly on a plane.",
                ),
            )
            for i, (question, answer, reason) in enumerate(questions, 1):
                choice = st.radio(
                    f"4.6.{i} {question}",
                    ("Choose", "True", "False"),
                    horizontal=True,
                    key=f"u4_concept_{i}",
                )
                if choice != "Choose":
                    st.write(
                        ("Correct. " if (choice == "True") == answer else "Incorrect. ")
                        + reason
                    )
            return
        if example == "Exercise 4.7 — Regions":
            st.markdown(
                "**Feasible region:** all points satisfying every constraint. **Infeasible region:** points violating at least one constraint."
            )
            self.worked(st, "Example 4.1", "u4_regions")
            return
        if example in ("Exercise 4.3", "Exercise 4.4"):
            goal = st.radio(
                "Goal",
                ["min", "max"],
                index=["min", "max"].index(EXAMPLES[example][0]),
                key="u4_practice_goal_" + example,
            )
        else:
            goal = EXAMPLES[example][0]
        if st.button("Show solution", key="u4_practice_show"):
            st.session_state["u4_practice_result"] = (example, goal)
        if st.session_state.get("u4_practice_result") == (example, goal):
            self.worked(
                st,
                example,
                "u4_practice_" + str(list(EXAMPLES).index(example)) + "_" + goal,
                goal,
            )

    # // Function Name : worked
    # // Description   : Solve and visualize a selected reference problem.
    # // Input         : self, st, example, key, goal
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def worked(self, st, example, key, goal=None):
        """Reuse the existing solver and graphical workspace without mutation."""
        direction, obj, cons = EXAMPLES[example]
        p = ConstrainedProblem.parse(goal or direction, obj, cons)
        r = GraphicalSolver().solve(p)
        st.latex(
            r"\text{"
            + ("Minimize" if p.goal == "min" else "Maximize")
            + r"}\quad f="
            + sp.latex(p.objective)
        )
        st.info(r.message)
        st.table(
            [
                {"Parameter": "Status", "Value": r.status.capitalize()},
                {"Parameter": "Decision point", "Value": format_value(r.point)},
                {"Parameter": "Objective value", "Value": format_value(r.value)},
            ]
        )
        st.dataframe(pd.DataFrame(r.candidates))
        GraphWorkspace().render(st, p, r, key)
