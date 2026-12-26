"""Shared Chapter 4/5 model conversion and method comparison."""

import re
import numpy as np
from .number_formatter import format_value
import sympy as sp
from .constrained import ConstrainedProblem, GraphicalSolver
from .linear_programming import LinearProgram, SimplexSolver


class LPIntegration:
    """Preserve constraints when comparing the two chapter methods."""

    # // Function Name : from_question
    # // Description   : Parse explicit mathematical LP questions.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    @staticmethod
    def from_question(question):
        """Accept explicit objective and constraints, not arbitrary word problems."""
        question = question.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
        names = sorted(
            set(re.findall(r"(?<![A-Za-z_])x[1-9][0-9]*\b", question)), key=lambda n: int(n[1:])
        )
        if not names or names != [f"x{i+1}" for i in range(len(names))]:
            raise ValueError("Use consecutive decision variables x1, x2, ...")
        p = ConstrainedProblem.from_question(question, ",".join(names))
        return LPIntegration.convert(p, require_bounds=False)

    # // Function Name : convert
    # // Description   : Convert a linear constrained model without dropping restrictions.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    @staticmethod
    def convert(problem, require_bounds=True):
        """Require explicit nonnegative bounds for Unit 4; Unit 5 declares them by convention."""
        if not problem.linear():
            raise ValueError("Simplex requires linear objectives and constraints.")
        v = problem.variables
        if problem.objective.subs(dict.fromkeys(v, 0)) != 0:
            raise ValueError("Objective constants are not supported by this LP interface.")
        if require_bounds and any(
            not any(not r.equality and r.expression == -x for r in problem.constraints)
            for x in v
        ):
            raise ValueError(
                "Comparison requires explicit nonnegative bounds for every variable."
            )
        A = []
        b = []
        senses = []
        for r in problem.constraints:
            if not r.equality and any(r.expression == -x for x in v):
                continue
            # Keep the user's inequality orientation for RHS sensitivity.
            orientation = -1 if " >= " in r.source and not r.equality else 1
            A.append([orientation * float(r.expression.coeff(x)) for x in v])
            b.append(-orientation * float(r.expression.subs(dict.fromkeys(v, 0))))
            senses.append("=" if r.equality else ">=" if orientation == -1 else "<=")
        if not A:
            A = [[0.0] * len(v)]
            b = [0.0]
            senses = ["<="]
        return LinearProgram(
            [float(problem.objective.coeff(x)) for x in v], A, b, senses, problem.goal
        )

    # // Function Name : graph_problem
    # // Description   : Create equivalent two-variable graphical model.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    @staticmethod
    def graph_problem(model):
        """Retain every LP constraint and the declared nonnegative bounds."""
        if len(model.c) != 2:
            raise ValueError("Graphical method requires two variables.")
        obj = "+".join(f"({v})*x{i+1}" for i, v in enumerate(model.c))
        cons = (
            "\n".join(
                "+".join(f"({v})*x{i+1}" for i, v in enumerate(a)) + s + str(rhs)
                for a, s, rhs in zip(model.A, model.senses, model.b)
            )
            + "\nx1,x2>=0"
        )
        return ConstrainedProblem.parse(model.goal, obj, cons)

    # // Function Name : recommendations
    # // Description   : Explain applicability without suggesting unsupported methods.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    @staticmethod
    def recommendations(problem):
        """Return method applicability for a graphical model."""
        rows = [
            {
                "Method": "Graphical optimization",
                "Applicability": (
                    "Recommended" if len(problem.variables) == 2 else "Not applicable"
                ),
                "Reason": (
                    "Two-variable visualization; nonlinear candidates may require further proof."
                    if len(problem.variables) == 2
                    else "Requires two variables."
                ),
            }
        ]
        try:
            LPIntegration.convert(problem)
            rows.append(
                {
                    "Method": "Simplex",
                    "Applicability": "Applicable",
                    "Reason": "Linear model with explicit nonnegative bounds.",
                }
            )
        except ValueError as exc:
            rows.append(
                {
                    "Method": "Simplex",
                    "Applicability": "Not applicable to current input",
                    "Reason": str(exc),
                }
            )
        return rows

    # // Function Name : compare
    # // Description   : Compare statuses and objective values on identical models.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    @staticmethod
    def compare(model, simplex=None, graphical=None):
        """Do not require identical points when alternate optima exist."""
        p = LPIntegration.graph_problem(model)
        s = SimplexSolver().solve(model) if simplex is None else simplex
        g = GraphicalSolver().solve(p) if graphical is None else graphical
        gs = "optimal" if g.status == "multiple" else g.status
        agree = s["status"] == gs
        if s["status"] == "optimal":
            agree = (
                agree
                and g.value is not None
                and s["objective"] is not None
                and bool(np.isclose(s["objective"], g.value, rtol=1e-8, atol=1e-7))
            )
        elif s["status"] not in ("infeasible", "unbounded"):
            agree = False
        return [
            {
                "Method": "Simplex",
                "Status": s["status"],
                "Point": format_value(None if s["point"] is None else tuple(s["point"])),
                "Objective": s["objective"],
            },
            {
                "Method": "Graphical",
                "Status": g.status,
                "Point": format_value(g.point),
                "Objective": g.value,
            },
        ], agree
