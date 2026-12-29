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
