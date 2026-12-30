"""Present the first actual numerical update, never an LLM-generated solution."""

import pandas as pd
import sympy as sp
from .expression_parser import ExpressionParser
from .number_formatter import format_value
from .ui_components import display_frame


class WorkedSteps:
    """Explain a recorded computation with substitutions and stopping checks."""

    # // Function Name : single_variable
    # // Description   : Explain the initial computation for each Unit 2 method.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : cls, st, run, digits
    # // Output        : See return value and docstring.
    # // Date          : 26/12/2026
    @classmethod
    def single_variable(cls, st, run, digits=6):
        st.subheader("First iteration — worked solution")
        analysis = run.analysis
        result = run.internal_result
        if not result.iterations:
            st.info("No iteration was required or completed. " + run.result.message)
            return
        row = result.iterations[0]

        # // Function Name : fmt
        # // Description   : See function implementation.
        # // Input         : value
        # // Output        : See return value and docstring.
        # // Author        : Aditya Bhaskar Sanap
        # // Date          : 26/12/2026
        def fmt(value):
            return format_value(value, digits)

        expression = ExpressionParser().parse(analysis.expression)
        if analysis.goal == "maximize":
            expression = -expression
            st.caption(
                "For maximization, calculations below minimize g = −f. The history shows the original objective."
            )
        st.latex("g=" + sp.latex(expression))
        if analysis.goal == "minimize":
            st.caption("Here g = f, the original minimization objective.")
        method = analysis.method
        tolerance = analysis.parameters.get("tolerance")
        if method in ("bisection", "secant", "newton_raphson"):
            x = next(iter(expression.free_symbols))
            st.latex("g'=" + sp.latex(sp.diff(expression, x)))
            st.latex("g''=" + sp.latex(sp.diff(expression, x, 2)))
        if method in ("bisection", "secant"):
            a, b, x = (fmt(row[k]) for k in ("lower", "upper", "x"))
            ga, gb, gx = (fmt(row[k]) for k in ("g_lower", "g_upper", "derivative"))
            st.write(f"1. Initial derivative bracket: [{a}, {b}].")
            st.latex(rf"g'({a})={ga},\quad g'({b})={gb}")
            st.write("2. Compute the new point.")
            if method == "bisection":
                st.latex(rf"x_m=\frac{{a+b}}{{2}}=\frac{{{a}+({b})}}{{2}}\approx {x}")
            else:
                st.latex(
                    rf"x_s=a-\frac{{g'(a)(b-a)}}{{g'(b)-g'(a)}}={a}-\frac{{({ga})({b}-({a}))}}{{{gb}-({ga})}}\approx {x}"
                )
            st.write("3. Evaluate the derivative and objective.")
            st.latex(rf"g'({x})\approx {gx},\quad g({x})\approx {fmt(row['fx'])}")
            if tolerance is None:
                st.write("4. Use the requested iteration count; no tolerance was supplied.")
                stationary = row["derivative"] == 0
            else:
                st.write(
                    f"4. Check |g′| = {fmt(abs(row['derivative']))} against tolerance {fmt(tolerance)}."
                )
                stationary = abs(row["derivative"]) <= tolerance
            if stationary:
                st.write(
                    "Derivative criterion met; curvature is checked before reporting convergence."
                )
            else:
                bounds = (
                    (row["x"], row["upper"])
                    if row["derivative"] < 0
                    else (row["lower"], row["x"])
                )
                st.write(f"Retain the derivative sign bracket {fmt(bounds)}.")
        elif method == "newton_raphson":
            x, g, h = (fmt(row[k]) for k in ("x", "first_derivative", "second_derivative"))
            st.write("1. Evaluate the objective and both derivatives at the initial guess.")
            st.latex(
                rf"x_0={x},\quad g(x_0)={fmt(row['fx'])},\quad g'(x_0)={g},\quad g''(x_0)={h}"
            )
            if tolerance is None:
                st.write("2. Use the requested iteration count; no tolerance was supplied.")
                stationary = row["first_derivative"] == 0
            else:
                st.write(
                    f"2. Check |g′| = {fmt(abs(row['first_derivative']))} against tolerance {fmt(tolerance)}."
                )
                stationary = abs(row["first_derivative"]) <= tolerance
            if stationary:
                st.write("Stationarity criterion met; check curvature.")
            elif row["second_derivative"] == 0:
                st.write("Zero curvature: the Newton update is undefined.")
            else:
                nxt = row.get(
                    "next_x", row["x"] - row["first_derivative"] / row["second_derivative"]
                )
                st.latex(
                    rf"x_1=x_0-\frac{{g'(x_0)}}{{g''(x_0)}}={x}-\frac{{{g}}}{{{h}}}\approx {fmt(nxt)}"
                )
                if "next_x" not in row and len(result.iterations) == 1:
                    st.caption(
                        "Calculated trial update; see stopping status to determine whether it was recorded."
                    )
        elif method in ("golden_section", "interval_halving"):
            a, b = fmt(row["lower"]), fmt(row["upper"])
            st.write(f"1. Start with interval [{a}, {b}].")
            if method == "golden_section":
                st.latex(r"q=\frac{\sqrt{5}-1}{2},\quad x_1=b-q(b-a),\quad x_2=a+q(b-a)")
            else:
                st.latex(
                    r"x_m=\frac{a+b}{2},\quad x_1=a+\frac{b-a}{4},\quad x_2=b-\frac{b-a}{4}"
                )
                st.latex(rf"x_m={fmt(row['mid'])},\quad g(x_m)={fmt(row['fm'])}")
            st.write("2. Calculate the trial points and their objective values.")
            st.latex(rf"x_1={fmt(row['x1'])},\quad x_2={fmt(row['x2'])}")
            st.latex(rf"g(x_1)={fmt(row['f1'])},\quad g(x_2)={fmt(row['f2'])}")
            st.write(
                "3. Compare the samples and retain the interval containing the estimated minimum."
            )
            st.latex(rf"[a_1,b_1]=[{fmt(row['next_lower'])},{fmt(row['next_upper'])}]")
            if tolerance is None:
                st.write(
                    f"4. Relative interval width = {fmt(row['relative_width'])}; continue for the requested iteration count."
                )
            else:
                st.write(
                    f"4. Relative interval width = {fmt(row['relative_width'])}; tolerance = {fmt(tolerance)}."
                )
        elif method in ("fixed_bracketing", "variable_bracketing"):
            st.write("1. Start at the lower bound and evaluate the first sample.")
            st.latex(rf"x_0={fmt(row['x'])},\quad g(x_0)={fmt(row['fx'])}")
            delta = analysis.parameters["delta"]
            st.latex(rf"\Delta={fmt(delta)},\quad x_1=x_0+\Delta={fmt(row['x']+delta)}")
            if method == "variable_bracketing":
                ratio = analysis.parameters.get("ratio", (1 + 5**0.5) / 2)
                st.latex(rf"\Delta_1=\Delta\times {fmt(ratio)}={fmt(delta*ratio)}")
            if len(result.iterations) > 1:
                st.latex(rf"g(x_1)={fmt(result.iterations[1]['fx'])}")
            st.write(
                "Continue sampling until three points enclose a valley: g(a) > g(b) ≤ g(c). This finds a bracket, not a certified optimum."
            )
        else:
            st.write(f"1. Start from {fmt(row['previous'])} with step {fmt(row['alpha'])}.")
            st.write(
                "2. Test positive then negative coordinate changes. Retain a non-increasing trial."
            )
            if result.first_trials:
                st.table(display_frame(pd.DataFrame(result.first_trials), digits))
            if row["pattern_point"] is not None:
                exploration = [
                    trial["Trial"]
                    for trial in result.first_trials
                    if trial["Stage"] == "Coordinate exploration" and trial["Accepted"] is True
                ]
                exploratory_point = exploration[-1] if exploration else row["previous"]
                st.latex(
                    rf"x_p=2x_e-x_0=2{fmt(exploratory_point)}-{fmt(row['previous'])}={fmt(row['pattern_point'])}"
                )
                st.write(
                    "Explore from the pattern point and accept it only if it improves the exploratory result."
                )
            st.write(f"3. Recorded point: {fmt(row['point'])}; objective: {fmt(row['fx'])}.")
            st.write(
                f"4. If no strict improvement occurred, reduce the step by {fmt(analysis.parameters['delta'])} subject to tolerance {fmt(tolerance)}."
            )

    # // Function Name : graphical
    # // Description   : Explain a real candidate rather than inventing iterations.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : st, problem, result
    # // Output        : See return value and docstring.
    # // Date          : 26/12/2026
    @staticmethod
    def graphical(st, problem, result):
        st.subheader("Worked solution — candidate evaluation")
        st.write(
            "1. Set constraint boundaries equal to zero; retain only points that satisfy every constraint."
        )
        for constraint in problem.constraints:
            st.latex(
                sp.latex(constraint.expression) + ("=0" if constraint.equality else r"\leq0")
            )
        if not result.candidates:
            st.info("No finite candidates were recorded. " + result.message)
            return
        row = result.candidates[0]
        point = row["point"]
        sub = dict(zip(problem.variables, point))
        st.write(f"2. First recorded candidate: {format_value(point)} ({row['kind']}).")
        active = [c for c in problem.constraints if abs(float(c.expression.subs(sub))) <= 1e-7]
        if row["kind"] == "Boundary intersection" and len(active) >= 2:
            st.write(
                "The following active boundary equations intersect at this candidate (within numerical tolerance)."
            )
            for constraint in active:
                st.latex(sp.latex(constraint.expression) + "=0")
            from itertools import combinations

            for first, second in combinations(active, 2):
                if not all(
                    sp.Poly(c.expression, *problem.variables).total_degree() <= 1
                    for c in (first, second)
                ):
                    continue
                matrix, rhs = sp.linear_eq_to_matrix(
                    [first.expression, second.expression], problem.variables
                )
                determinant = matrix.det()
                if determinant == 0:
                    continue
                st.latex("A=" + sp.latex(matrix) + r",\quad b=" + sp.latex(rhs))
                st.latex(r"\det(A)=" + sp.latex(determinant))
                st.latex(r"x=A^{-1}b=" + sp.latex(matrix.inv() * rhs))
                break
        st.write("3. Substitute the point into every constraint.")
        st.table(
            [
                {
                    "Constraint": c.source,
                    "Residual": format_value(float(c.expression.subs(sub))),
                    "Satisfied": (
                        abs(float(c.expression.subs(sub))) <= 1e-7
                        if c.equality
                        else float(c.expression.subs(sub)) <= 1e-7
                    ),
                }
                for c in problem.constraints
            ]
        )
        st.write("4. Evaluate the objective.")
        st.latex(
            "f("
            + ",".join(map(format_value, point))
            + r")\approx "
            + format_value(row["value"])
        )
        st.write(
            "Feasible candidate."
            if row["feasible"]
            else "Infeasible candidate; exclude it from the optimum comparison."
        )
        st.caption(
            "Graphical optimization enumerates candidates rather than performing numerical iterations. The candidate table contains all evaluations."
        )

    # // Function Name : simplex
    # // Description   : Reproduce the first recorded pivot with elementary row operations.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : st, history
    # // Output        : See return value and docstring.
    # // Date          : 26/12/2026
    @staticmethod
    def simplex(st, history):
        st.subheader("First iteration — worked solution")
        if not history:
            st.info("No tableau was recorded.")
            return
        row = next((r for r in history if "pivot" in r), None)
        if row is None:
            st.info("No pivot was performed. Review the initial tableau and solver status.")
            return
        tableau = row["tableau"]
        i = row["basis"].index(row["leaving"])
        j = row["names"].index(row["entering"])
        names = row["basis"] + ["Objective"]
        columns = row["names"] + ["RHS"]
        st.write(f"1. Initial tableau for the first recorded pivot (Phase {row['phase']}).")
        st.dataframe(display_frame(pd.DataFrame(tableau, index=names, columns=columns)))
        st.write(
            f"2. Entering variable: {row['entering']}. Objective-row entry: {format_value(tableau[-1,j])}."
        )
        st.write(
            "3. Divide RHS by each positive entering-column coefficient. Choose the minimum nonnegative ratio."
        )
        st.table(
            [
                {"Basic variable": name, "Ratio": format_value(value)}
                for name, value in row["ratios"].items()
            ]
        )
        st.write(
            f"Leaving variable: {row['leaving']}; pivot element: {format_value(row['pivot'])}."
        )
        updated = tableau.copy()
        updated[i] /= tableau[i, j]
        st.latex(rf"R_{{{i+1}}}\leftarrow R_{{{i+1}}}/{format_value(row['pivot'])}")
        for k in range(len(tableau)):
            if k == i:
                continue
            multiplier = tableau[k, j]
            st.latex(
                rf"R_{{{k+1}}}\leftarrow R_{{{k+1}}}-({format_value(multiplier)})R_{{{i+1}}}"
            )
            updated[k] -= multiplier * updated[i]
        names[i] = row["entering"]
        st.write("4. Tableau after the pivot.")
        st.dataframe(display_frame(pd.DataFrame(updated, index=names, columns=columns)))
        st.caption(
            "Continue with the recorded tableau history below; Phase I and Phase II use different objective rows."
        )

    # // Function Name : tableau_history
    # // Description   : Display the complete iteration summary and one selectable full tableau with pivot data.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : st, history
    # // Output        : See return value and docstring.
    # // Date          : 26/12/2026
    @staticmethod
    def tableau_history(st, history, key="tableau_history"):
        st.subheader("Iteration table")
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Tableau": i + 1,
                        "Phase": row["phase"],
                        "Entering": row.get("entering", "—"),
                        "Leaving": row.get("leaving", "—"),
                        "Pivot": format_value(row.get("pivot")),
                        "Tableau objective": format_value(row["tableau"][-1, -1]),
                    }
                    for i, row in enumerate(history)
                ]
            ),
            hide_index=True,
            width="stretch",
        )
        if not history:
            return
        step = (
            st.slider("Inspect tableau", 1, len(history), 1, key=key) if len(history) > 1 else 1
        )
        row = history[step - 1]
        st.markdown(f"**Tableau {step} — Phase {row['phase']}**")
        st.dataframe(
            display_frame(
                pd.DataFrame(
                    row["tableau"],
                    index=row["basis"] + ["Objective"],
                    columns=row["names"] + ["RHS"],
                )
            )
        )
        if "pivot" in row:
            st.caption("Minimum ratio test")
            st.table(
                [
                    {"Basic variable": name, "Ratio": format_value(value)}
                    for name, value in row["ratios"].items()
                ]
            )
