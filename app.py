"""Local Streamlit interface for the numerical optimization solver."""

from pathlib import Path
from tempfile import TemporaryDirectory
import matplotlib

matplotlib.use("Agg")
from optimization_solver.engine import OptimizationEngine
from optimization_solver.analyzer import OptimizationAnalyzer, QuestionParameters
from optimization_solver.reporting import IterationReporter
from optimization_solver.expression_parser import ExpressionParser
import sympy as sp
from optimization_solver.number_formatter import format_value, iteration_count
from optimization_solver.ui_components import display_frame, record_table, compact_figure
import pandas as pd
from optimization_solver.question_assistant import AssistantPanel
from optimization_solver.workspace_ui import WorkspaceUI
from optimization_solver.worked_steps import WorkedSteps

EXAMPLES = {
    "Automatic selection": "Minimize f(x) = x**2 + 54/x over [2,5] with tolerance 0.01",
    "Fixed Interval Bracketing": "Minimize f(x) = 2 - 4*x + exp(x) over [0,2.7] using fixed interval with delta 0.5",
    "Variable Interval Bracketing": "Minimize f(x) = 2 - 4*x + exp(x) over [0,2.7] using variable interval with delta 0.5",
    "Golden Section Search": "Minimize f(x) = 2 - 4*x + exp(x) over [0.5,2.61] using Golden Section Search with tolerance 0.001",
    "Interval Halving": "Minimize f(x) = (x-3)**2 over [0,5] using Interval Halving with tolerance 0.001",
    "Newton-Raphson": "Minimize f(x) = x**2 + 54/x using Newton-Raphson with initial guess 1 and tolerance 0.01",
    "Bisection": "Minimize f(x) = x**2 + 54/x over [2,5] using Bisection with tolerance 0.01",
    "Secant": "Minimize f(x) = x**2 + 54/x over [2,5] using Secant with tolerance 0.01",
    "Univariate Search": "Minimize f(x,y) = (x-2)**2 + (y+1)**2 using Univariate Search with initial point (0,0) alpha=0.5 delta=0.1 tolerance=0.01",
    "Hooke-Jeeves": "Minimize f(x,y) = (x-2)**2 + (y+1)**2 using Hooke-Jeeves with initial point (0,0) alpha=0.5 delta=0.1 tolerance=0.01",
    "Maximization": "Maximize f(t) = 3 + 14*t - 5*t**2 over [0,5] using Golden Section Search with tolerance 0.001",
}

METHOD_OPTIONS = tuple(k for k in EXAMPLES if k != "Maximization")
# Additional practice questions; not claimed as verbatim textbook exercises.
EXAMPLES.update(
    {
        "Practice 01 — Rational (Bisection)": "Minimize f(x) = x**2 + 128/x over [2,6] using Bisection with tolerance 0.01",
        "Practice 02 — Quartic (Interval Halving)": "Minimize f(x) = x**4 - 8*x**2 + 16 over [1,4] using Interval Halving with tolerance 0.01",
        "Practice 03 — Cubic (Golden Section)": "Minimize f(x) = x**3 - 6*x**2 + 9*x + 15 over [2,5] using Golden Section Search with tolerance 0.01",
        "Practice 04 — Rational (Secant)": "Minimize f(x) = x**2 + 250/x over [2,8] using Secant with tolerance 0.01",
        "Practice 05 — Rational (Automatic)": "Minimize f(x) = x**2 + 54/x over [2,5] with tolerance 0.01",
        "Practice 06 — Quadratic (Newton)": "Minimize f(x) = (x-4)**2 using Newton-Raphson with initial guess 2 and tolerance 0.01",
        "Practice 07 — Fixed Bracket": "Minimize f(x) = (x-3)**2 over [0,6] using fixed interval with delta 0.5",
        "Practice 08 — Variable Bracket": "Minimize f(x) = (x-3)**2 over [0,8] using variable interval with delta 0.5",
        "Practice 09 — Coordinate Search": "Minimize f(x,y) = (x-1)**2+(y-2)**2 using Univariate Search with initial point (0,0) alpha=0.5 delta=0.1 tolerance=0.01",
        "Practice 10 — Pattern Search": "Minimize f(x1,x2) = x1-x2+2*x1**2+2*x1*x2+x2**2 using Hooke-Jeeves with initial point (0,0) alpha=0.8 delta=0.1 tolerance=0.1",
    }
)


# //////////////////////////////////////////////////////////////
# // Function Name : execute
# // Description   : Solve and collect downloadable files in memory.
# // Input         : question, precision, graphs
# // Output        : Engine result, file bytes, warnings
# // Author        : Aditya Bhaskar Sanap
# // Date          : 01/12/2026
# //////////////////////////////////////////////////////////////
def execute(question, precision=6, graphs=True, *, method_override=None):
    """Run the backend and collect exports before removing temporary files."""
    engine = OptimizationEngine()
    run = engine.solve(question, method_override=method_override)
    with TemporaryDirectory() as folder:
        paths, warnings = engine.export(
            run, Path(folder) / "result", graphs=graphs, precision=precision
        )
        files = {p.name: p.read_bytes() for p in paths}
    return run, files, warnings


# //////////////////////////////////////////////////////////////
# // Function Name : result_coordinates
# // Description   : Format decision coordinates and objective separately.
# // Input         : analysis, result, digits
# // Output        : coordinate label, objective label, curve point
# // Author        : Aditya Bhaskar Sanap
# // Date          : 02/12/2026
# //////////////////////////////////////////////////////////////
def result_coordinates(analysis, result, digits):
    """Return display labels without confusing decision and objective coordinates."""
    objective = (
        format_value(result.objective_value, digits)
        if result.objective_value is not None
        else "Unavailable"
    )
    if result.solution is None:
        return "Unavailable", objective, None
    values = [format_value(v, digits) for v in result.solution]
    names = analysis.variables
    point = (
        ", ".join(f"{name} = {value}" for name, value in zip(names, values))
        if len(names) == len(values)
        else ", ".join(values)
    )
    curve = (
        "(" + values[0] + ", " + objective + ")"
        if len(values) == 1 and result.objective_value is not None
        else None
    )
    return point, objective, curve


# //////////////////////////////////////////////////////////////
# // Function Name : render_problem_summary
# // Description   : Present parameters and derivatives without raw JSON.
# // Input         : st, analysis
# // Output        : None
# // Author        : Aditya Bhaskar Sanap
# // Date          : 02/12/2026
# //////////////////////////////////////////////////////////////
def render_problem_summary(st, analysis, digits=6):
    """Render a compact parameter table and symbolic equations."""
    a = analysis
    parser = ExpressionParser()
    st.markdown("**Objective function**")
    st.latex(
        "f("
        + ",".join(sp.latex(sp.Symbol(v)) for v in a.variables)
        + ")="
        + sp.latex(parser.parse(a.expression))
    )
    fixed_count = a.parameters.get("tolerance", True) is None
    labels = {
        "lower": "Lower bound",
        "upper": "Upper bound",
        "tolerance": "Tolerance",
        "initial": "Initial point",
        "alpha": "Initial step size",
        "delta": "Step increment / reduction",
        "max_iterations": "Requested iterations" if fixed_count else "Maximum iterations",
        "ratio": "Expansion ratio",
    }
    methods = {
        "fixed_bracketing": "Fixed Interval Bracketing",
        "variable_bracketing": "Variable Interval Bracketing",
        "golden_section": "Golden Section Search",
        "interval_halving": "Interval Halving",
        "newton_raphson": "Newton–Raphson",
        "bisection": "Bisection",
        "secant": "Secant",
        "univariate_search": "Univariate Search",
        "hooke_jeeves": "Hooke–Jeeves",
    }
    rows = [
        {"Parameter": "Goal", "Value": a.goal.capitalize()},
        {"Parameter": "Method", "Value": methods.get(a.method, str(a.method))},
        {"Parameter": "Variables", "Value": ", ".join(a.variables)},
    ]
    if a.domain:
        rows.append(
            {
                "Parameter": "Stated domain",
                "Value": " and ".join(
                    f"{a.variables[0]} {op} {bound:g}" for op, bound in a.domain
                ),
            }
        )
    rows.extend(
        {
            "Parameter": labels.get(k, k.replace("_", " ").capitalize()),
            "Value": (
                "Not supplied (fixed iteration count)"
                if k == "tolerance" and fixed_count
                else format_value(v, digits)
            ),
        }
        for k, v in a.parameters.items()
    )
    st.table(rows)
    if a.derivatives:
        st.markdown("**Derivatives**")
        for name, value in a.derivatives.items():
            prefix = {"first": r"f'", "second": r"f''"}.get(name)
            try:
                equation = sp.latex(parser.parse(value))
                st.latex(
                    (
                        prefix + "(" + sp.latex(sp.Symbol(a.variables[0])) + ")="
                        if prefix and len(a.variables) == 1
                        else ""
                    )
                    + equation
                )
            except ValueError:
                st.write(name.capitalize() + " derivative:", value)


# //////////////////////////////////////////////////////////////
# // Function Name : main
# // Description   : Configure application and dispatch selected unit.
# // Input         : None
# // Output        : None
# // Author        : Aditya Bhaskar Sanap
# // Date          : 05/12/2026
# //////////////////////////////////////////////////////////////
def main():
    """Render the local Streamlit application with session-scoped results."""
    import streamlit as st

    st.set_page_config(page_title="Intelligent Optimization Solver", layout="wide")
    from optimization_solver.learning.navigation import UnitNavigation

    UnitNavigation().render(st, render_solver)


# //////////////////////////////////////////////////////////////
# // Function Name : render_solver
# // Description   : Render the existing Unit 2 interface.
# // Input         : st
# // Output        : None
# // Author        : Aditya Bhaskar Sanap
# // Date          : 05/12/2026
# //////////////////////////////////////////////////////////////
def render_solver(st):
    """Render the unchanged numerical solver interface."""
    st.title("Single Variable Optimization Methods")
    from optimization_solver.learning.unit2 import UnitTwoLab

    st.caption("A. J. Kulkarni, Optimization Methods and Algorithms (2025), Chapter 2")
    workspace = st.radio(
        "Workspace", WorkspaceUI.WORKSPACES, horizontal=True, key="u2_workspace"
    )
    if workspace != "Numerical Solver":
        UnitTwoLab().render(st, workspace, EXAMPLES)
        return
    pending = st.session_state.pop("u2_pending_question", None)
    if pending is not None:
        st.session_state["question"] = pending
        st.session_state["input_mode"] = "Natural language"
        for state_key in ("function_profile", "comparison", "completed"):
            st.session_state.pop(state_key, None)
    example = st.sidebar.selectbox("Example library", list(EXAMPLES))
    load_example = st.sidebar.button("Load Example", key="load_example")
    if load_example or "question" not in st.session_state:
        st.session_state.question = EXAMPLES[example]
    if load_example:
        for state_key in ("function_profile", "comparison", "completed"):
            st.session_state.pop(state_key, None)
        st.session_state.input_mode = "Natural language"
    precision = st.sidebar.slider("Display precision", 0, 12, 6)
    graphs = st.sidebar.checkbox("Generate graphs", True)
    st.subheader("Problem input")
    mode = st.radio(
        "Input mode",
        ["Natural language", "Structured input"],
        horizontal=True,
        key="input_mode",
    )
    if mode == "Natural language":
        question = st.text_area("Optimization question", key="question", height=130)
        original_question = AssistantPanel.source(st, question, 2)
        question, _ai_suggestions = AssistantPanel.render(st, question, 2, "u2_ai")
    else:
        original_question = None
        goal = st.radio("Goal", ["Minimize", "Maximize"], horizontal=True, key="u2_goal")
        expr = st.text_input("Objective expression", "x**2 + 54/x")
        method = st.selectbox("Method", METHOD_OPTIONS)
        direct = method in ("Univariate Search", "Hooke-Jeeves")
        bracket = method in ("Fixed Interval Bracketing", "Variable Interval Bracketing")
        initial = direct or method == "Newton-Raphson"
        if method == "Automatic selection":
            initial = (
                st.radio("Starting information", ["Interval", "Initial point"])
                == "Initial point"
            )
        if initial:
            start = st.text_input("Initial point (scalar or tuple)", "(0,0)" if direct else "1")
            params = " with initial point " + start
        else:
            lo = st.number_input("Lower bound", value=2.0)
            hi = st.number_input("Upper bound", value=5.0)
            params = f" over [{lo},{hi}]"
        if not bracket:
            tol = st.number_input("Tolerance", min_value=1e-12, value=0.01, format="%.12g")
            params += f" tolerance {tol}"
        if direct or (initial and method == "Automatic selection"):
            alpha = st.number_input("Alpha", min_value=1e-12, value=0.5)
            delta = st.number_input("Delta", min_value=1e-12, value=0.1)
            params += f" alpha={alpha} delta={delta}"
        elif bracket:
            delta = st.number_input("Delta", min_value=1e-12, value=0.5)
            params += f" delta={delta}"
        with st.expander("Advanced settings"):
            limit = st.number_input(
                "Maximum iterations", min_value=1, max_value=100000, value=1000
            )
        params += f" maximum iterations {limit}"
        question = f"{goal} {expr}{params}" + (
            "" if method == "Automatic selection" else " using " + method
        )
        st.caption("Review the entered parameters, then analyze the problem.")
    reanalyze = st.session_state.pop("u2_reanalyze", False)
    if st.button("Analyze and recommend methods", key="u2_analyze") or reanalyze:
        st.session_state.pop("function_profile", None)
        st.session_state.pop("completed", None)
        st.session_state.pop("comparison", None)
        try:
            from optimization_solver.function_analyzer import FunctionAnalyzer

            request = OptimizationAnalyzer().analyze(question, _rank=False)
            if request.constraints:
                raise ValueError(
                    "; ".join(request.missing) or "General constraints are not supported."
                )
            supplied = QuestionParameters.extract(question)
            bounds = (
                (supplied["lower"], supplied["upper"])
                if all(k in supplied for k in ("lower", "upper"))
                else None
            )
            profile = FunctionAnalyzer().analyze(request.expression, request.goal, bounds)
            st.session_state.function_profile = (question, profile, bounds)
        except Exception as exc:
            st.error(f"Function analysis unavailable: {exc}")
    selected_method = None
    comparison_figure = None
    selection_blocked = False
    if (
        "function_profile" in st.session_state
        and st.session_state.function_profile[0] == question
    ):
        from optimization_solver.analysis_dashboard import AnalysisDashboard

        _, profile, *saved_bounds = st.session_state.function_profile
        AnalysisDashboard().render(
            st, profile, saved_bounds[0] if saved_bounds else None, precision
        )
        from optimization_solver.recommendation import MethodIntent, RecommendationEngine
        from optimization_solver.stopping import StoppingCriteria

        try:
            recommender = RecommendationEngine()
            eligible_rows = recommender.ranked(question, original_question=original_question)
            requested = OptimizationAnalyzer().analyze(question, _rank=False)
            explicit = MethodIntent.requested(
                original_question if original_question is not None else question, 2
            )
            ranked = tuple(row.method for row in eligible_rows)
            by_id = {row.method: row for row in eligible_rows}
            pending_methods = ()
            if not ranked or (explicit and explicit not in ranked):
                pending_methods = recommender.pending(
                    question, original_question=original_question
                )
            if pending_methods and ranked:
                pending_methods = tuple(
                    row for row in pending_methods if row.method == explicit
                )[:1]
                if pending_methods:
                    ranked = ranked[:2]
            if pending_methods:
                WorkspaceUI.missing_controls(st, question, original_question, pending_methods)
            if ranked or not pending_methods:
                WorkspaceUI.recommendations(
                    st,
                    [
                        {
                            "Method": by_id[m].name,
                            "Status": by_id[m].status,
                            "Reason": recommender.compact_reason(by_id[m]),
                            "Stopping criterion": StoppingCriteria.scalar(
                                m,
                                OptimizationAnalyzer()
                                .analyze(question, method_override=m, _rank=False)
                                .parameters,
                            ),
                        }
                        for m in ranked
                    ],
                )
            eligible = {m: by_id[m].name for m in ranked}
            if (
                explicit
                and explicit not in eligible
                and not any(row.method == explicit for row in pending_methods)
            ):
                st.warning(
                    "Requested method is not eligible. Select an alternative or revise the inputs."
                )
            if eligible:
                selection_blocked = False
                from hashlib import sha256

                selection_key = sha256((question + repr(ranked)).encode()).hexdigest()
                selected_method = st.selectbox(
                    "Method to solve",
                    list(eligible),
                    format_func=eligible.get,
                    key="selected_" + selection_key,
                )
                candidates = [m for m in ranked if not by_id[m].preliminary]
                chosen = st.multiselect(
                    "Methods to compare",
                    candidates,
                    format_func=eligible.get,
                    key="compare_" + selection_key,
                )
                if st.button("Compare selected methods", disabled=len(chosen) < 2):
                    from optimization_solver.comparison import MethodComparison

                    try:
                        st.session_state.comparison = (
                            question,
                            MethodComparison().compare(
                                question, chosen, original_question=original_question
                            ),
                        )
                    except ValueError as exc:
                        st.session_state.pop("comparison", None)
                        st.warning(str(exc))
                if st.session_state.get("comparison", (None,))[0] == question:
                    from optimization_solver.comparison import MethodComparison

                    runs = st.session_state.comparison[1]
                    st.dataframe(
                        display_frame(pd.DataFrame(MethodComparison().table(runs)), precision),
                        hide_index=True,
                        width="stretch",
                        height=35 * (len(runs) + 1) + 3,
                    )
                    st.caption(
                        "Time includes parsing and solver execution. Compare stopping criteria and objective accuracy, not iteration counts alone. Gap is relative to best observed converged result, not exact error."
                    )
                    import plotly.graph_objects as go

                    fig = go.Figure()
                    for item in runs:
                        if item.result:
                            from optimization_solver.interactive_visualization import (
                                InteractiveVisualizer,
                            )

                            try:
                                for trace in (
                                    InteractiveVisualizer(item.result).convergence_figure().data
                                ):
                                    trace.name = eligible.get(item.method, item.method)
                                    fig.add_trace(trace)
                            except (ValueError, TypeError, KeyError):
                                pass
                    if fig.data:
                        fig.update_layout(
                            xaxis_title="Iteration", yaxis_title="Recorded convergence value"
                        )
                        st.caption(
                            "Compares the best objective sample recorded in each outer iteration."
                        )
                        comparison_figure = compact_figure(fig, precision)
            else:
                selection_blocked = True
                if not pending_methods:
                    st.info(
                        "No eligible method. Review required inputs: "
                        + "; ".join(
                            requested.missing or ["Mathematical suitability not established."]
                        )
                    )
        except (ValueError, TypeError, NotImplementedError) as exc:
            st.warning(f"Method recommendations unavailable: {exc}")
    if st.button(
        "Solve optimization problem",
        key="u2_solve",
        type="primary",
        disabled=selection_blocked or selected_method is None,
    ):
        st.session_state.pop("completed", None)
        try:
            analysis = OptimizationAnalyzer().analyze(question, method_override=selected_method)
            if not analysis.ready or analysis.constraints:
                st.error(
                    "Request incomplete or unsupported: "
                    + "; ".join(analysis.missing + analysis.constraints)
                )
            else:
                with st.spinner("Solving and generating reports…"):
                    st.session_state.completed = (
                        question,
                        precision,
                        execute(question, precision, graphs, method_override=selected_method),
                    )
        except Exception as exc:
            st.error(f"{type(exc).__name__}: {exc}")
    if (
        "completed" not in st.session_state
        or st.session_state.completed[0] != question
        or st.session_state.completed[2][0].analysis.method != selected_method
    ):
        if comparison_figure is not None:
            st.subheader("Method comparison graph")
            st.plotly_chart(comparison_figure, width="stretch")
        return
    solved_question, digits, (run, files, warnings) = st.session_state.completed
    a, r = run.analysis, run.result
    st.caption("Result for: " + solved_question)
    cols = st.columns(3)
    point, objective, curve = result_coordinates(a, r, digits)
    cols[0].metric(
        (
            "Estimated decision variable"
            if len(a.variables) == 1
            else "Estimated decision variables"
        ),
        point,
    )
    cols[1].metric("Objective value", objective)
    if curve is not None:
        st.caption("Estimated point on objective curve (x, f(x)): " + curve)
    cols[2].metric("Iterations", iteration_count(r))
    if r.converged:
        st.success(r.message)
    elif (
        a.parameters.get("tolerance", True) is None
        and len(r.iterations) == a.parameters.get("max_iterations")
        and r.message.startswith("Completed")
    ):
        st.info(r.message)
    else:
        st.warning(r.message)
    if r.bracket is not None:
        st.write("Final bracket: " + format_value(r.bracket, digits))
    if a.method in ("hooke_jeeves", "univariate_search"):
        st.caption(
            "Reaching an improved point does not itself satisfy the stopping test. "
            "The search checks for improvement at smaller step sizes until alpha reaches "
            "the specified tolerance; an iteration with no better point is still a search iteration."
        )
    st.caption("Convergence does not guarantee global optimality.")
    analysis_tab, iterations_tab, graphs_tab, exports_tab = st.tabs(
        ["Analysis", "Iterations", "Graphs", "Downloads"]
    )
    with analysis_tab:
        render_problem_summary(st, a, digits)
        for warning in a.warnings:
            st.warning(warning)
    with iterations_tab:
        WorkedSteps.single_variable(st, run, digits)
        st.subheader("Iteration table")
        frame = IterationReporter(r, digits).table()
        st.dataframe(display_frame(frame, digits), width="stretch", hide_index=True)
    with graphs_tab:
        if r.iterations:
            try:
                from optimization_solver.interactive_visualization import InteractiveVisualizer

                visual = InteractiveVisualizer(run)
                step = (
                    st.slider("Iteration", 1, len(r.iterations), len(r.iterations))
                    if len(r.iterations) > 1
                    else 1
                )
                surface = (
                    st.radio("View", ("Contour", "3D surface"), horizontal=True) == "3D surface"
                    if len(a.variables) == 2
                    else False
                )
                row = r.iterations[step - 1]
                st.markdown("**Method diagram**")
                st.markdown(visual.primary_description(surface))
                st.plotly_chart(
                    compact_figure(visual.primary_figure(step, surface), digits),
                    width="stretch",
                )
                st.markdown("**Iteration details**")
                record_table(st, row, digits)
                if len(a.variables) == 1 and any(
                    k in row for k in ("derivative", "first_derivative")
                ):
                    st.markdown("**Additional derivative view**")
                    st.markdown(visual.description(surface))
                    st.plotly_chart(
                        compact_figure(visual.figure(step), digits),
                        width="stretch",
                    )
                    if a.method == "secant":
                        st.markdown("**Objective curve only**")
                        st.plotly_chart(
                            compact_figure(visual.figure(step, objective_view=True), digits),
                            width="stretch",
                        )
                if "lower" in row and "upper" in row:
                    st.markdown("**Interval narrowing**")
                    st.markdown(
                        "Shows how the lower and upper search bounds move closer together at each step."
                    )
                    st.plotly_chart(
                        compact_figure(visual.interval_figure(), digits), width="stretch"
                    )
                st.markdown("**Objective history**")
                st.markdown(
                    "Shows the best objective sample recorded in each iteration; it need not improve every time."
                )
                st.plotly_chart(
                    compact_figure(visual.convergence_figure(), digits), width="stretch"
                )
            except (ValueError, ImportError) as exc:
                st.info(f"Interactive view unavailable: {exc}")
        if comparison_figure is not None:
            st.subheader("Method comparison graph")
            st.plotly_chart(comparison_figure, width="stretch")
        for warning in warnings:
            st.warning(warning)
    with exports_tab:
        st.subheader("Reports")
        for name, data in files.items():
            if not name.endswith(".png"):
                st.download_button(
                    "Download " + name, data, file_name=name, key="download_" + name
                )
        static_graphs = [(name, data) for name, data in files.items() if name.endswith(".png")]
        if static_graphs:
            st.subheader("Static graphs")
            for name, data in static_graphs:
                st.image(data, caption=name)
                st.download_button(
                    "Download " + name, data, file_name=name, key="download_" + name
                )


if __name__ == "__main__":
    main()
