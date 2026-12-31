"""Solver-first Chapter 3 orchestration, independent of Streamlit."""

import re
import math
import sympy as sp
import pandas as pd
from .gradient import GradientProblem
from ..method_intent import MethodIntent
from ..analyzer import NUM, QuestionParameters
from .unit3_content import TABLE_COLUMNS


class GradientSolver:
    """Analyze explicit question templates and execute textbook methods."""

    METHODS = ("Steepest Descent Method", "Conjugate Gradient Method")
    EXAMPLES = {
        "3.3 / 3.4 Example 3.1": "Minimize f(x) = x1^2+2*x2^2-4*x1-2*x1*x2 with initial point (1,1) and accuracy 0.09",
        "3.3 / 3.4 Example 3.2": "Minimize f(x) = 3*x1^2+x2^2 with initial point (4,4) and accuracy 0.09",
        "Exercise 3.7 Rosenbrock": "Minimize f(x) = 100*(x2-x1^2)^2+(1-x1)^2 with initial point (1,1) for 4 iterations",
        "Exercise 3.8 Sphere": "Minimize f(x) = x1^2+x2^2 with initial point (2,2) for 4 iterations",
        "Exercise 3.9 Himmelblau": "Minimize f(x) = (x1^2+x2-11)^2+(x1+x2^2-7)^2 with initial point (3.5,4) for 4 iterations",
        "Exercise 3.10 Himmelblau": "Minimize f(x) = (x1^2+x2-11)^2+(x1+x2^2-7)^2 with initial point (3,-3) for 4 iterations",
    }

    # // Function Name : parse
    # // Description   : Parse a complete supported question without silently dropping constraints.
    # // Input         : self, question
    # // Output        : Computed result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def parse(self, question):
        """Parse a complete supported question without silently dropping constraints."""
        question = QuestionParameters.normalize_notation(question)
        question = QuestionParameters.strip_recommendation_request(question)
        derivative_free = MethodIntent.derivative_free(question)
        if derivative_free:
            raise ValueError(
                "Gradient methods require derivatives; a derivative-free method is necessary."
            )
        question, explicit = MethodIntent.strip_instruction(question, 3)
        if QuestionParameters.has_restrictions(question):
            raise ValueError(
                "Gradient methods do not enforce general constraints. Use the constrained workspace."
            )
        if explicit:
            alias = MethodIntent.ALIASES[3][explicit]
            question = re.sub(
                r"\s+(?:using|use|apply|by|via|with)\s+(?:the\s+)?(?:"
                + alias
                + r")(?:\s+method)?(?=\s*[,;.]?\s+(?:with\s+initial|starting\s+from|starting\s+at|starting\s+point|start\s+from|from))",
                "",
                question,
                flags=re.I,
            )
        match = re.fullmatch(
            r"\s*(minimi[sz]e|maximi[sz]e)\s+(?:the\s+)?(?:function\s+)?(?:f\([^)]*\)\s*=\s*)?(.+?)"
            r"\s*[,;.]?\s+(?:(?:with|starting from|from)\s+(?:(?:the|an?)\s+)?"
            r"(?:initial\s+(?:solution\s+)?(?:point|guess)\s*(?:of|=|:)?\s*)?"
            r"|(?:starting point|starting at|start from|x_?0)\s*(?:=|:)?\s*)"
            r"\(([^()]*)\)\s*[,;.]?\s*(.*)",
            question.strip().rstrip("."),
            re.I | re.S,
        )
        if not match:
            raise ValueError(
                "Use: Minimize f(x) = expression with initial point (1,1) and accuracy 0.09 for 4 iterations."
            )
        goal, source, coords, tail = match.groups()
        point = [sp.Rational(v.strip()) for v in coords.split(",")]
        declared = QuestionParameters.declared_variables(question)
        names = declared if len(declared) == len(point) and declared != ("x",) else None
        if len(declared) > 1 and names is None:
            raise ValueError("Initial coordinates must match the declared function arguments.")
        source = QuestionParameters.normalize_expression(source.rstrip(",; "), declared)
        eps, limit = 0.09, 40
        seen = set()
        count_token = QuestionParameters.iteration_count_token()
        while tail.strip():
            tail = tail.strip().lstrip(",;.").strip()
            if not tail:
                break
            m = re.match(
                rf"(?:and\s+)?(?:with\s+)?(?:(?:a|the)\s+)?(?:accuracy|tolerance|epsilon|ε)\s*(?:=|of|is|:)?\s*({NUM})(?=$|[\s,;.])",
                tail,
                re.I,
            )
            if m and "eps" not in seen:
                eps = float(m[1])
                seen.add("eps")
                tail = tail[m.end() :]
                continue
            m = re.match(
                rf"(?:and\s+)?(?:(?:for|with|perform(?:ing)?|run|carry\s+out|complete)\s+)?"
                rf"(?:(?:exactly|maximum(?:\s+of)?)\s+)?({count_token})\s+iterations?\b",
                tail,
                re.I,
            )
            if not m:
                m = re.match(
                    rf"(?:and\s+)?(?:with\s+)?(?:max(?:imum)?\s+iterations?|iteration\s+limit|number\s+of\s+iterations)"
                    rf"\s*(?:=|of|is|:)?\s*({count_token})(?=$|[\s,;.])",
                    tail,
                    re.I,
                )
            if m and "limit" not in seen:
                limit = QuestionParameters.iteration_budget(m[1] + " iterations")
                if type(limit) is not int:
                    raise ValueError("Iteration count must be a positive integer.")
                seen.add("limit")
                tail = tail[m.end() :]
                continue
            raise ValueError("Unsupported or repeated question parameter: " + tail)
        if "limit" in seen and "eps" not in seen:
            eps = None
        if (eps is not None and (not math.isfinite(eps) or eps <= 0)) or not 1 <= limit <= 100:
            raise ValueError("Accuracy must be positive and iteration limit 1–100.")
        problem = GradientProblem(source, len(point), names)
        problem.vector(point)
        return dict(
            problem=problem,
            point=point,
            epsilon=eps,
            limit=limit,
            goal="minimize" if goal.lower().startswith("min") else "maximize",
            method=explicit,
            default_accuracy=not seen,
            default_limit="limit" not in seen,
        )

    # // Function Name : analyze
    # // Description   : Classify curvature conservatively and explain both method statuses.
    # // Input         : self, request
    # // Output        : Computed result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def analyze(self, request, original_question=None):
        """Rank quadratic and nonlinear cases using curvature and initial direction evidence."""
        p = request["problem"]
        h = sp.hessian(p.expression, p.variables)
        sign = 1 if request["goal"] == "minimize" else -1
        effective = sign * h
        quadratic = not h.free_symbols
        definite = quadratic and effective.is_positive_definite is True
        c = sign * p.gradient.subs(dict(zip(p.variables, request["point"])))
        norm = math.sqrt(float(c.dot(c)))
        eps = request["epsilon"]
        already_stationary = norm == 0 if eps is None else norm <= eps
        explicit = (
            MethodIntent.requested(original_question, 3)
            if original_question is not None
            else request.get("method")
        )
        reason = "Local stationary search only; every analytical step must be improving."
        if MethodIntent.derivative_free(original_question):
            return h, [
                dict(
                    Method=m,
                    Status="Not applicable",
                    Reason="Gradient methods require derivatives.",
                )
                for m in self.METHODS
            ]
        if already_stationary:
            at_start = effective.subs(dict(zip(p.variables, request["point"])))
            if norm == 0 and at_start.is_positive_semidefinite is False:
                return h, [
                    dict(
                        Method=m,
                        Status="Not applicable",
                        Reason="Initial point is stationary with negative effective curvature; neither method can move toward an optimum from this point.",
                    )
                    for m in self.METHODS
                ]
        # For a positive-definite quadratic, both first directions are identical.
        # If Hc is proportional to c, the exact line search can finish in one step.
        one_step = False
        if definite and not already_stationary:
            eigenvalue = c.dot(effective * c) / c.dot(c)
            one_step = all(sp.simplify(v) == 0 for v in effective * c - eigenvalue * c)
        if not definite and not already_stationary:
            try:
                transformed = (
                    p
                    if sign == 1
                    else GradientProblem(
                        str(-p.expression), len(p.variables), tuple(map(str, p.variables))
                    )
                )
                transformed.line_search(request["point"], -c)
            except (ValueError, ArithmeticError, TypeError, NotImplementedError) as exc:
                return h, [
                    dict(
                        Method=m,
                        Status="Not applicable",
                        Reason="Initial analytical descent step unavailable: " + str(exc),
                    )
                    for m in self.METHODS
                ]
        preferred = explicit or (
            self.METHODS[0] if already_stationary or one_step or not definite else self.METHODS[1]
        )
        rows = []
        for i, method in enumerate(self.METHODS):
            if definite:
                status = "Recommended" if method == preferred else "Applicable"
                if already_stationary:
                    detail = "Initial gradient criterion already satisfied; no update is needed."
                elif one_step:
                    detail = "Initial gradient is a Hessian eigenvector; exact line search reaches the minimum in one update. Both methods start identically."
                elif i:
                    detail = "Positive-definite effective quadratic; conjugate directions avoid repeatedly discarding prior search information."
                else:
                    detail = "Negative gradient gives a descent direction; suitable for this effective quadratic."
            else:
                status = "Conditional"
                detail = (
                    "Initial gradient criterion satisfied; curvature and optimality still require checking."
                    if already_stationary
                    else reason
                    + (
                        " Steepest descent recalculates its direction each step."
                        if not i
                        else " Conjugate directions may lose descent on nonlinear objectives."
                    )
                )
            if explicit == method:
                detail += " Explicitly requested."
            rows.append(dict(Method=method, Status=status, Reason=detail))
        if not definite and preferred == self.METHODS[1]:
            rows.reverse()
        return h, rows

    # // Function Name : solve
    # // Description   : Run the chosen textbook recurrence, transforming maximization explicitly.
    # // Input         : self, request, method
    # // Output        : Computed result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def solve(self, request, method):
        """Run the chosen textbook recurrence, transforming maximization explicitly."""
        if method not in self.METHODS:
            raise ValueError("Unknown method.")
        p = request["problem"]
        sign = 1 if request["goal"] == "minimize" else -1
        effective = (
            p
            if sign == 1
            else GradientProblem(str(-p.expression), len(p.variables), tuple(map(str, p.variables)))
        )
        result = (
            effective.steepest(request["point"], request["epsilon"], request["limit"])
            if method == self.METHODS[0]
            else effective.conjugate(request["point"], request["epsilon"], request["limit"])
        )
        return effective, result, sign

    # // Function Name : table
    # // Description   : Build the nine textbook iteration columns with original objective values.
    # // Input         : self, result, sign
    # // Output        : Computed result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def table(self, result, sign=1):
        """Build the nine textbook iteration columns with original objective values."""
        records = []
        for r in result["rows"]:
            records.append(
                [
                    r["k"],
                    str(tuple(float(v) for v in r["point"])),
                    str(tuple(float(v) for v in r["gradient"])),
                    r["norm"],
                    str(tuple(float(v) for v in r["direction"])),
                    float(r["alpha"]),
                    f"f′={float(r['residual']):.6g}; f″={float(r['curvature']):.6g}",
                    str(tuple(float(v) for v in r["updated"])),
                    sign * float(r["value"]),
                ]
            )
        return pd.DataFrame(records, columns=TABLE_COLUMNS)
