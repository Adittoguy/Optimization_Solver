"""Shared Streamlit presentation for the five course workspaces."""

from .number_formatter import format_value


class WorkspaceUI:
    """Keep labels, equation syntax and method rankings consistent."""

    WORKSPACES = ("Numerical Solver", "Learn the Methods", "Examples & Exercises")

    # // Function Name : equation_text
    # // Description   : Convert an LP preset into readable algebraic input.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : coefficients
    # // Output        : See return value and docstring.
    # // Date          : 26/12/2026
    @staticmethod
    def equation_text(coefficients):
        terms = []
        for index, value in enumerate(coefficients, 1):
            if value == 0:
                continue
            magnitude = format_value(abs(value), 15)
            term = f"x{index}" if abs(value) == 1 else f"{magnitude}*x{index}"
            if value < 0:
                terms.append("- " + term)
            else:
                terms.append(("+ " if terms else "") + term)
        return " ".join(terms) or "0"

    # // Function Name : lp_input
    # // Description   : Preserve all declared variables, constraints and nonnegative bounds.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : cls, c, A, b, senses
    # // Output        : See return value and docstring.
    # // Date          : 26/12/2026
    @classmethod
    def lp_input(cls, c, A, b, senses):
        objective = cls.equation_text(c)
        lines = [
            f"{cls.equation_text(row)} {sense} {format_value(rhs, 15)}"
            for row, sense, rhs in zip(A, senses, b)
        ]
        lines.append(",".join(f"x{i+1}" for i in range(len(c))) + " >= 0")
        return objective, "\n".join(lines)

    # // Function Name : question
    # // Description   : Build the same explicit equation form for Units 4 and 5.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : goal, objective, constraints
    # // Output        : See return value and docstring.
    # // Date          : 26/12/2026
    @staticmethod
    def question(goal, objective, constraints):
        return f"{'Minimize' if goal == 'min' else 'Maximize'} {objective}\nSubject to\n{constraints}"

    # // Function Name : equation_fields
    # // Description   : Render shared algebraic goal, objective and constraints.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : st, goal, objective, constraints, key
    # // Output        : See return value and docstring.
    # // Date          : 26/12/2026
    @staticmethod
    def equation_fields(st, goal, objective, constraints, key):
        goal = st.radio(
            "Goal",
            ("min", "max"),
            index=("min", "max").index(goal),
            format_func=lambda value: "Minimize" if value == "min" else "Maximize",
            horizontal=True,
            key=key + "_goal",
        )
        objective = st.text_input("Objective expression", objective, key=key + "_objective")
        constraints = st.text_area(
            "Constraints (one per line)",
            constraints,
            key=key + "_constraints",
            height=150,
        )
        return goal, objective, constraints

    # // Function Name : missing_controls
    # // Description   : Let students explicitly complete missing numeric inputs for an otherwise suitable method.
    # // Author        : Aditya Bhaskar Sanap
    @staticmethod
    def missing_controls(st, question, original_question, rows):
        from hashlib import sha256
        from .analyzer import OptimizationAnalyzer, QuestionParameters
        from .question_assistant import Interpretation
        from .method_intent import MethodIntent

        key = "u2_complete_" + sha256(question.encode()).hexdigest()[:16]
        labels = {
            "initial": "Initial point",
            "lower": "Lower bound",
            "upper": "Upper bound",
            "alpha": "Initial step size (alpha)",
            "delta": "Step reduction / increment (delta)",
            "tolerance": "Tolerance (epsilon)",
        }
        st.subheader("Suitable methods — inputs needed")
        st.table(
            [
                {
                    "Method": row.name,
                    "Required inputs": ", ".join(labels[k] for k in row.missing),
                    "Reason": row.reason,
                }
                for row in rows
            ]
        )
        st.caption(
            "Supply the missing values before solving. No numerical controls are invented."
        )
        by_method = {row.method: row for row in rows}
        chosen = st.selectbox(
            "Method to complete",
            list(by_method),
            format_func=lambda m: by_method[m].name,
            key=key + "_method",
        )
        row = by_method[chosen]
        with st.form(key + "_" + chosen):
            supplied = {}
            for field in row.missing:
                if field == "initial":
                    supplied[field] = st.text_input(
                        labels[field], placeholder="e.g. (2,1)", key=key + chosen + field
                    )
                else:
                    supplied[field] = st.number_input(
                        labels[field], value=None, format="%.12g", key=key + chosen + field
                    )
            submitted = st.form_submit_button("Apply values and analyze")
        if not submitted:
            return
        if any(value is None or value == "" for value in supplied.values()):
            st.warning("Enter every required value.")
            return
        parts = []
        if "initial" in supplied:
            parts.append("initial point " + supplied["initial"])
        if "lower" in supplied or "upper" in supplied:
            controls = QuestionParameters.extract(question)
            lo, hi = supplied.get("lower", controls.get("lower")), supplied.get(
                "upper", controls.get("upper")
            )
            if lo is None or hi is None:
                st.warning("Supply both search bounds.")
                return
            parts.append(f"over [{lo},{hi}]")
        for field in ("alpha", "delta", "tolerance"):
            if field in supplied:
                parts.append(f"{field}={supplied[field]}")
        completed = question.strip().rstrip(".") + " with " + " ".join(parts)
        try:
            analysis = OptimizationAnalyzer().analyze(
                completed, method_override=chosen, _rank=False
            )
            if not analysis.ready:
                st.warning("Review values: " + "; ".join(analysis.missing))
                return
        except (ValueError, ArithmeticError) as exc:
            st.warning(str(exc))
            return
        source = original_question or question
        if not MethodIntent.requests(source, 2):
            completed += " using " + row.name
            source += " using " + row.name
        st.session_state["om_routed_proposal"] = Interpretation(
            completed, (), unit=2, source_question=source
        )
        st.session_state["u2_pending_question"] = completed
        st.session_state["u2_reanalyze"] = True
        st.rerun()

    # // Function Name : recommendations
    # // Description   : Present at most three eligible options, ordered by preference.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : st, rows, requested
    # // Output        : See return value and docstring.
    # // Date          : 26/12/2026
    @staticmethod
    def recommendations(st, rows, requested=()):
        by_method = {row["Method"]: row for row in rows}
        status_order = {"Recommended": 0, "Applicable": 1, "Preliminary": 2, "Conditional": 3}
        eligible = {
            method: row
            for method, row in by_method.items()
            if row.get("Status", row.get("Applicability", "Applicable")) in status_order
        }
        # The caller supplies local mathematical evidence and priority order.
        # Only an explicit user request may override it.
        ranked = tuple(
            dict.fromkeys(
                tuple(method for method in requested if method in eligible) + tuple(eligible)
            )
        )[:3]
        st.subheader("Recommended methods")
        if not ranked:
            st.info("No method meets the current requirements. Check the problem inputs.")
        else:
            table = []
            for index, method in enumerate(ranked, 1):
                row = dict(by_method[method])
                suitability = row.pop("Status", row.pop("Applicability", "Applicable"))
                if suitability == "Recommended" and index != 1:
                    suitability = "Applicable"
                if index == 1 and method in requested and suitability == "Applicable":
                    suitability = "Recommended"
                    row["Reason"] = (
                        row.get("Reason", "") + " Explicitly requested and eligible."
                    )
                row = {
                    "Rank": index,
                    "Method": row.pop("Method"),
                    "Suitability": suitability,
                    **row,
                }
                table.append(row)
            st.table(table)
            st.caption(
                "Ranked using mathematical applicability and method requirements; not AI opinion or measured runtime."
            )
        return ranked
