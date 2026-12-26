"""Solver-first Chapter 3 orchestration, independent of Streamlit."""

import re
import math
import sympy as sp
import pandas as pd
from .gradient import GradientProblem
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
        explicit = None
        for method in self.METHODS:
            pattern = (
                r"\s+using\s+"
                + re.escape(method.removesuffix(" Method"))
                + r"(?:\s+method)?\s*\.?$"
            )
            if re.search(pattern, question, re.I):
                question = re.sub(pattern, "", question, flags=re.I)
                explicit = method
                break
        match = re.fullmatch(
            r"\s*(minimize|maximize)\s+(?:f\(x\)\s*=\s*)?(.+?)\s+with\s+initial\s+(?:solution\s+)?point\s*\(([^()]*)\)\s*(.*)",
            question.strip().rstrip("."),
            re.I,
        )
        if not match:
            raise ValueError(
                "Use: Minimize f(x) = expression with initial point (1,1) and accuracy 0.09 for 4 iterations."
            )
        goal, source, coords, tail = match.groups()
        point = [sp.Rational(v.strip()) for v in coords.split(",")]
        eps, limit = 0.09, 40
        seen = set()
        while tail.strip():
            tail = tail.strip()
            m = re.match(
                r"(?:and\s+)?(?:accuracy|tolerance|epsilon|ε)\s*=?\s*(\d*\.?\d+(?:e[+-]?\d+)?)\b",
                tail,
                re.I,
            )
            if m and "eps" not in seen:
                eps = float(m[1])
                seen.add("eps")
                tail = tail[m.end() :]
                continue
            m = re.match(r"(?:and\s+)?(?:for\s+|maximum\s+)?(\d+)\s+iterations?\b", tail, re.I)
            if m and "limit" not in seen:
                limit = int(m[1])
                seen.add("limit")
                tail = tail[m.end() :]
                continue
            raise ValueError("Unsupported or repeated question parameter: " + tail)
        if "limit" in seen and "eps" not in seen:
            eps = 1e-12
        if not math.isfinite(eps) or eps <= 0 or not 1 <= limit <= 100:
            raise ValueError("Accuracy must be positive and iteration limit 1–100.")
        problem = GradientProblem(source, len(point))
        problem.vector(point)
        return dict(
            problem=problem,
            point=point,
            epsilon=eps,
            limit=limit,
            goal=goal.lower(),
            method=explicit,
        )

    # // Function Name : analyze
    # // Description   : Classify curvature conservatively and explain both method statuses.
    # // Input         : self, request
    # // Output        : Computed result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def analyze(self, request):
        """Classify curvature conservatively and explain both method statuses."""
        p = request["problem"]
        h = sp.hessian(p.expression, p.variables)
        quadratic = not h.free_symbols
        effective = h if request["goal"] == "minimize" else -h
        definite = quadratic and effective.is_positive_definite is True
        rows = []
        for i, method in enumerate(self.METHODS):
            status = ("Recommended" if i == 1 else "Applicable") if definite else "Conditional"
            reason = (
                (
                    "Positive-definite effective Hessian; conjugate directions can reduce iterations."
                    if i
                    else "Negative gradient gives a local descent direction."
                )
                if definite
                else "Local stationary search only; a valid improving analytical step must exist."
            )
            rows.append(dict(Method=method, Status=status, Reason=reason))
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
        effective = p if sign == 1 else GradientProblem(str(-p.expression), len(p.variables))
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
