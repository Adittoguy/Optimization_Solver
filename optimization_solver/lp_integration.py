"""Shared Chapter 4/5 model conversion and method comparison."""

import re
import numpy as np
from .number_formatter import format_value
from .method_intent import MethodIntent
from .analyzer import QuestionParameters
from .stopping import StoppingCriteria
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
        question, _ = MethodIntent.strip_instruction(question, 5)
        question = QuestionParameters.normalize_notation(question)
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
    def recommendations(problem, unit=4, original_question=None):
        """Rank constrained methods by dimension, linearity, task and verified conversion."""
        if unit not in (4, 5):
            raise ValueError("Constrained recommendations require Unit 4 or 5.")
        is_lp = isinstance(problem, LinearProgram)
        dimension = len(problem.c) if is_lp else len(problem.variables)
        linear = is_lp or problem.linear()
        explicit = MethodIntent.requested(original_question, unit)
        text = (original_question or "").lower()
        graph = dict(
            Method="Graphical optimization",
            Applicability="Applicable" if dimension == 2 else "Not applicable",
            Reason=(
                "Two-variable linear model; visualize the feasible region and compare corner solutions."
                if dimension == 2 and linear
                else (
                    "Two-variable nonlinear model; feasible boundary/interior candidates may require further proof."
                    if dimension == 2
                    else "Graphical solver requires exactly two decision variables."
                )
            ),
            **{
                "Stopping criterion": StoppingCriteria.constrained(
                    "Graphical optimization", linear
                )
            },
        )
        if dimension == 2 and not linear:
            graph["Applicability"] = "Conditional"
        simplex = dict(
            Method="Simplex",
            Applicability="Applicable",
            Reason="Linear objective and constraints with nonnegative variables; tableau method scales beyond two variables.",
            **{"Stopping criterion": StoppingCriteria.constrained("Simplex")},
        )
        if not is_lp:
            try:
                LPIntegration.convert(problem)
            except ValueError as exc:
                simplex["Applicability"] = "Not applicable to current input"
                simplex["Reason"] = str(exc)
        rows = [graph, simplex]
        eligible = [
            row for row in rows if row["Applicability"] in ("Applicable", "Conditional")
        ]
        if explicit and any(row["Method"] == explicit for row in eligible):
            preferred = explicit
        elif dimension != 2:
            preferred = "Simplex"
        elif not linear or simplex["Applicability"] != "Applicable":
            preferred = "Graphical optimization"
        elif re.search(
            r"\b(?:tableau|basis|basic feasible|reduced cost|shadow price|sensitivity)\b", text
        ):
            preferred = "Simplex"
            simplex[
                "Reason"
            ] += " The requested algebraic or sensitivity information requires a basis."
        elif re.search(
            r"\b(?:visuali[sz]e|plot|graphically|feasible region|corner points?)\b", text
        ):
            preferred = "Graphical optimization"
            graph["Reason"] += " Matches the requested visualization."
        else:
            preferred = "Graphical optimization" if unit == 4 else "Simplex"
        for row in eligible:
            if row["Method"] == preferred:
                if row["Applicability"] == "Applicable":
                    row["Applicability"] = "Recommended"
                if row["Method"] == explicit:
                    row["Reason"] += " Explicitly requested."
        rows.sort(key=lambda row: (row["Method"] != preferred, row not in eligible))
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
                "Stopping criterion": StoppingCriteria.constrained("Simplex"),
            },
            {
                "Method": "Graphical",
                "Status": g.status,
                "Point": format_value(g.point),
                "Objective": g.value,
                "Stopping criterion": StoppingCriteria.constrained("Graphical optimization"),
            },
        ], agree
