"""Streamlit solver dashboard for Chapter 3."""

import io
import pandas as pd
import sympy as sp
import plotly.graph_objects as go
from ..question_assistant import AssistantPanel
from ..workspace_ui import WorkspaceUI
from ..recommendation import MethodIntent
from ..stopping import StoppingCriteria
from .gradient_solver import GradientSolver
from .gradient_labs import GradientLabs
from optimization_solver.ui_components import display_frame, compact_figure
from optimization_solver.number_formatter import format_value


class GradientDashboard:
    """Present analysis, method selection, detailed solutions and exports."""

    # // Function Name : render
    # // Description   : Render the default solver with persistent results keyed by question.
    # // Input         : self, st
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def render(self, st):
        """Render the default solver with persistent results keyed by question."""
        solver = GradientSolver()
        example = st.sidebar.selectbox(
            "Example library", list(solver.EXAMPLES), key="u3_solver_example"
        )
        if (
            st.sidebar.button("Load Example", key="u3_solver_load")
            or "u3_question" not in st.session_state
        ):
            st.session_state["u3_question"] = solver.EXAMPLES[example]
            st.session_state["u3_input"] = "Natural language"
        st.subheader("Problem input")
        mode = st.radio(
            "Input mode",
            ["Natural language", "Structured input"],
            key="u3_input",
            horizontal=True,
        )
        if mode == "Natural language":
            question = st.text_area("Optimization question", key="u3_question", height=130)
            original_question = AssistantPanel.source(st, question, 3)
            question, _ai_suggestions = AssistantPanel.render(st, question, 3, "u3_ai")
        else:
            original_question = None
            goal = st.radio("Goal", ["Minimize", "Maximize"], key="u3_goal", horizontal=True)
            source = st.text_input("Objective expression", "x1^2+x2^2", key="u3_expr")
            point = st.text_input("Initial point", "(1,1)", key="u3_start")
            eps = st.number_input(
                "Accuracy", min_value=1e-12, value=0.09, format="%.12g", key="u3_eps"
            )
            with st.expander("Advanced settings"):
                limit = st.number_input(
                    "Maximum iterations", min_value=1, max_value=100, value=40, key="u3_limit"
                )
            question = f"{goal} f(x) = {source} with initial point {point} and accuracy {eps} for {limit} iterations"
            st.caption("Review the entered parameters, then analyze the problem.")
        graphs = st.sidebar.checkbox("Generate graphs", True, key="u3_graphs")
        if st.button("Analyze and recommend methods", key="u3_analyze"):
            st.session_state.pop("u3_analysis", None)
            st.session_state.pop("u3_completed", None)
            try:
                st.session_state["u3_analysis"] = (question, solver.parse(question))
            except Exception as exc:
                st.error(f"Analysis unavailable: {exc}")
        saved = st.session_state.get("u3_analysis")
        if not saved or saved[0] != question:
            st.caption(
                "Enter an unconstrained polynomial objective with an initial point and accuracy or iteration count, then analyze."
            )
            return
        request = saved[1]
        if request.get("default_accuracy"):
            st.info(
                "No stopping control supplied. The existing gradient-workspace defaults are accuracy 0.09 and at most 40 iterations. Add an accuracy or iteration count to your question to change them before solving."
            )
        p = request["problem"]
        h, recs = solver.analyze(request, original_question=original_question)
        st.subheader("Problem analysis")
        st.latex("f(x)=" + sp.latex(p.expression))
        st.latex(r"\nabla f=" + sp.latex(p.gradient))
        st.latex("H=" + sp.latex(h))
        st.table(
            pd.DataFrame(
                {
                    "Parameter": [
                        "Goal",
                        "Variables",
                        "Initial point",
                        "Tolerance",
                        (
                            "Maximum iterations (default safety limit)"
                            if request.get("default_limit")
                            else "Maximum iterations"
                        ),
                    ],
                    "Value": [
                        request["goal"].capitalize(),
                        ", ".join(map(str, p.variables)),
                        str(tuple(request["point"])),
                        (
                            "Not supplied (fixed iteration count)"
                            if request["epsilon"] is None
                            else str(request["epsilon"])
                        ),
                        str(request["limit"]),
                    ],
                }
            )
        )
        ordered = sorted(recs, key=lambda row: row["Status"] != "Recommended")
        for row in ordered:
            row["Stopping criterion"] = StoppingCriteria.gradient(request)
        explicit = (
            MethodIntent.requested(original_question, 3)
            if original_question is not None and original_question != question
            else request.get("method")
        )
        ranked = WorkspaceUI.recommendations(st, ordered, (explicit,) if explicit else ())
        st.caption(
            "Conditional methods require a valid improving analytical step; local convergence is not a global guarantee."
        )
        if explicit and explicit not in ranked:
            st.warning(
                "Requested method is not eligible. Review the initial point and method conditions."
            )
        if not ranked:
            return
        options = list(ranked)
        method = st.selectbox("Method to solve", options, key="u3_method")
        chosen = ()
        compare = False
        if len(options) > 1:
            chosen = tuple(
                st.multiselect(
                    "Methods to compare",
                    options,
                    default=options,
                    key="u3_compare_methods",
                )
            )
            compare = st.button(
                "Compare selected methods",
                disabled=len(chosen) < 2,
                key="u3_compare",
            )
        solve = st.button("Solve optimization problem", key="u3_solve", type="primary")
        if solve or compare:
            try:
                # Distinguish the independent actions while retaining the existing
                # detailed results, graph and download rendering for both methods.
                selection = chosen if compare else method
                methods = chosen if compare else (method,)
                if len(methods) < (2 if compare else 1) or any(m not in ranked for m in methods):
                    raise ValueError("Select eligible methods before solving.")
                st.session_state["u3_completed"] = (
                    question,
                    selection,
                    [(m, *solver.solve(request, m)) for m in methods],
                )
            except Exception as exc:
                st.session_state.pop("u3_completed", None)
                st.error(f"Solution unavailable: {exc}")
        saved = st.session_state.get("u3_completed")
        if not saved or saved[0] != question:
            return
        selection = saved[1]
        if selection != (chosen if isinstance(selection, tuple) else method):
            return
        runs = saved[2]
        if len(runs) > 1:
            st.subheader("Method comparison")
            st.table(
                [
                    {
                        "Method": m,
                        "Point": format_value(tuple(float(v) for v in r["point"]), 6),
                        "Iterations": len(r["rows"]),
                        "Objective": sign * float(r["value"]),
                        "Gradient length": r["norm"],
                        "Stopping criterion": StoppingCriteria.gradient(request),
                        "Status": r["message"],
                    }
                    for m, p, r, sign in runs
                ]
            )
        for i, (m, p, r, sign) in enumerate(runs):
            self.result(st, solver, request, m, p, r, sign, graphs, "u3_result_" + str(i))

        if len(runs) > 1:
            if graphs:
                fig = go.Figure()
                for m, p, r, sign in runs:
                    fig.add_scatter(
                        x=list(range(len(r["rows"]) + 1)),
                        y=[sign * float(p.value(p.vector(request["point"])))]
                        + [sign * float(row["value"]) for row in r["rows"]],
                        name=m,
                        mode="lines+markers",
                    )
                fig.update_layout(xaxis_title="Iteration", yaxis_title="Original objective")
                st.plotly_chart(compact_figure(fig), width="stretch", key="u3_compare_chart")
                st.caption(
                    "Compare objective progress from the same initial point; fewer iterations need not mean lower runtime."
                )

    # // Function Name : result
    # // Description   : Render textbook steps, table, graph and CSV/XLSX/HTML downloads.
    # // Input         : self, st, solver, request, method, p, r, sign, graphs, key
    # // Output        : Computed result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def result(self, st, solver, request, method, p, r, sign, graphs, key):
        """Render textbook steps, table, graph and CSV/XLSX/HTML downloads."""
        st.subheader(method)
        if sign == -1:
            st.info(
                "Maximization is solved by minimizing −f. Analysis and graphs show f; iteration derivations use −f and table objective values refer to f."
            )
        cols = st.columns(3)
        cols[0].metric(
            "Estimated decision variables", format_value(tuple(float(v) for v in r["point"]), 6)
        )
        cols[1].metric("Objective value", format_value(sign * float(r["value"]), 6))
        cols[2].metric("Iterations", len(r["rows"]))
        if r["converged"] and "rules out" not in r["message"]:
            st.success(r["message"])
        elif r["message"].startswith("Completed"):
            st.info(r["message"])
        else:
            st.warning(r["message"])
        st.caption(
            f"Gradient length: {r['norm']:.6g}. Gradient stopping alone does not establish local or global optimality."
        )
        analysis_tab, iterations_tab, graphs_tab, downloads_tab = st.tabs(
            ["Analysis", "Iterations", "Graphs", "Downloads"]
        )
        with analysis_tab:
            original = request["problem"]
            st.markdown("**Objective function**")
            st.latex("f(x)=" + sp.latex(original.expression))
            st.table(
                pd.DataFrame(
                    {
                        "Parameter": [
                            "Goal",
                            "Method",
                            "Variables",
                            "Initial point",
                            "Tolerance",
                            "Maximum iterations",
                        ],
                        "Value": [
                            request["goal"].capitalize(),
                            method,
                            ", ".join(map(str, original.variables)),
                            str(tuple(request["point"])),
                            (
                                "Not supplied (fixed iteration count)"
                                if request["epsilon"] is None
                                else str(request["epsilon"])
                            ),
                            str(request["limit"]),
                        ],
                    }
                )
            )
            st.markdown("**Derivatives**")
            st.latex(r"\nabla f=" + sp.latex(original.gradient))
            st.latex("H=" + sp.latex(sp.hessian(original.expression, original.variables)))
        frame = solver.table(r, sign)
        with iterations_tab:
            st.subheader("First iteration — worked solution")
            rows = r["rows"]
            cg = method == solver.METHODS[1]
            st.write("Step 1: Initialize k = 0 and the supplied solution point.")
            if rows:
                k = 0
                row = rows[0]
                st.latex(r"x^{(k)}=" + sp.latex(row["point"]))
                st.write(
                    "Step 4: Evaluate current gradient."
                    if cg and k
                    else "Step 2: Evaluate gradient."
                )
                st.latex(
                    r"c^{(k)}="
                    + sp.latex(p.gradient)
                    + r"\big|_{x=x^{(k)}}="
                    + sp.latex(row["gradient"])
                )
                if cg and not k:
                    st.latex(r"d^{(0)}=-c^{(0)}=" + sp.latex(row["direction"]))
                st.write(
                    "Step 5: Check gradient length."
                    if cg and k
                    else "Step 3: Check gradient length."
                )
                st.latex(
                    r"\|c^{(k)}\|="
                    + sp.latex(sp.sqrt(row["gradient"].dot(row["gradient"])))
                    + (r">0" if request["epsilon"] is None else r">\varepsilon")
                )
                if cg and k:
                    st.write("Step 6: Compute conjugate direction.")
                    st.latex(
                        r"\beta^{(k)}=\frac{\|c^{(k)}\|^2}{\|c^{(k-1)}\|^2}="
                        + sp.latex(row["beta"])
                    )
                    st.latex(r"d^{(k)}=-c^{(k)}+\beta^{(k)}d^{(k-1)}=" + sp.latex(row["direction"]))
                elif not cg:
                    st.write("Step 4: Determine direction.")
                    st.latex(r"d^{(k)}=-c^{(k)}=" + sp.latex(row["direction"]))
                st.write("Step 7: Analytical step size." if cg else "Step 5: Analytical step size.")
                GradientLabs().line_details(st, p, row)
                st.write(
                    "Step 8: Update point and counter."
                    if cg
                    else "Step 6: Update point and counter."
                )
            else:
                st.latex(
                    r"c^{(0)}=" + sp.latex(p.gradient.subs(dict(zip(p.variables, r["point"]))))
                )
                st.caption("No successful updates; see stopping status above.")
            st.latex(r"\|c^{(final)}\|=" + sp.latex(sp.Float(r["norm"], 8)))
            st.caption(
                "Final gradient check: "
                + ("accuracy satisfied" if r["converged"] else "accuracy not satisfied")
            )
            st.subheader("Iteration table")
            st.dataframe(display_frame(frame, 6), width="stretch", hide_index=True)
        with graphs_tab:
            if not graphs:
                st.caption("Enable Generate graphs in the sidebar.")
            if graphs:
                GradientLabs().plots(
                    st,
                    request["problem"],
                    [request["point"]] + [list(row["updated"]) for row in rows],
                    key,
                    contour_first=(method == solver.METHODS[1]),
                )
                fig = go.Figure(
                    go.Scatter(
                        x=list(range(len(rows) + 1)),
                        y=[sign * float(p.value(p.vector(request["point"])))]
                        + [sign * float(row["value"]) for row in rows],
                        mode="lines+markers",
                    )
                )
                fig.update_layout(xaxis_title="Iteration", yaxis_title="Original objective")
                st.plotly_chart(compact_figure(fig), width="stretch", key=key + "_progress")
                st.caption("Objective value at each successive solution point.")
        with downloads_tab:
            st.download_button(
                "Download CSV",
                frame.to_csv(index=False),
                file_name=key + ".csv",
                mime="text/csv",
                key=key + "_csv",
            )
            buffer = io.BytesIO()
            frame.to_excel(buffer, index=False, engine="openpyxl")
            st.download_button(
                "Download Excel",
                buffer.getvalue(),
                file_name=key + ".xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key=key + "_xlsx",
            )
            if graphs:
                st.download_button(
                    "Download convergence graph",
                    fig.to_html(include_plotlyjs=True),
                    file_name=key + ".html",
                    mime="text/html",
                    key=key + "_html",
                )
