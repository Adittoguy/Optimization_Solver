"""Shared polynomial constraint model and two-variable graphical optimization."""

from dataclasses import dataclass
from itertools import combinations
import re
import numpy as np
import sympy as sp
from scipy.optimize import linprog
from .expression_parser import ExpressionParser
from .analyzer import QuestionParameters


@dataclass(frozen=True)
class Constraint:
    """Normalized residual: expression <= 0 or expression == 0."""

    expression: sp.Expr
    equality: bool
    source: str


@dataclass(frozen=True)
class ConstrainedProblem:
    """Validated objective and constraints; no implicit variable bounds."""

    goal: str
    objective: sp.Expr
    variables: tuple
    constraints: tuple

    # // Function Name : parse
    # // Description   : Parse explicit arithmetic, including textbook chained bounds.
    # // Input         : cls, goal, objective, constraints, variables
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    @classmethod
    def parse(cls, goal, objective, constraints, variables="x1,x2"):
        """Parse explicit arithmetic, including textbook chained bounds."""
        names = tuple(v.strip() for v in variables.split(","))
        if (
            not 1 <= len(names) <= 10
            or len(set(names)) != len(names)
            or any(
                not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,31}", n) or n in ("pi", "e")
                for n in names
            )
        ):
            raise ValueError("Provide 1–10 distinct variable names.")
        if goal not in ("min", "max"):
            raise ValueError("Goal must be min or max.")
        symbols = tuple(sp.Symbol(n, real=True) for n in names)
        parser = ExpressionParser()

        # // Function Name : polynomial
        # // Description   : Validate a finite real polynomial of degree at most two.
        # // Input         : text
        # // Output        : See return value and docstring.
        # // Author        : Aditya Bhaskar Sanap
        # // Date          : 05/12/2026
        def polynomial(text):
            """Validate a finite real polynomial of degree at most two."""
            text = text.replace("−", "-").replace("×", "*").replace("÷", "/")
            text = QuestionParameters.normalize_expression(text, names)
            expr = parser.parse(text)
            if not expr.free_symbols <= set(symbols) or not expr.is_polynomial(*symbols):
                raise ValueError(
                    "Only declared variables and polynomial expressions are supported."
                )
            p = sp.Poly(expr, *symbols)
            if p.total_degree() > 2 or any(not np.isfinite(float(c)) for c in p.coeffs()):
                raise ValueError("Only finite polynomials of degree at most two are supported.")
            return sp.expand(expr)

        rows = []
        for line in constraints.splitlines():
            line = (
                QuestionParameters.normalize_notation(line)
                .strip()
                .replace("≤", "<=")
                .replace("≥", ">=")
                .replace("==", "=")
            )
            if not line:
                continue
            # Expand textbook x1,x2 >= 0 and chained bounds.
            parts = re.split(r"(<=|>=|=)", line)
            if len(parts) not in (3, 5):
                raise ValueError("Use <=, >= or = in each constraint.")
            for i in range(0, len(parts) - 2, 2):
                left, op, right = parts[i : i + 3]
                for a in left.split(","):
                    for b in right.split(","):
                        residual = polynomial(a) - polynomial(b)
                        rows.append(
                            Constraint(
                                -residual if op == ">=" else residual,
                                op == "=",
                                f"{a.strip()} {op} {b.strip()}",
                            )
                        )
        if not rows or len(rows) > 30:
            raise ValueError("Provide 1–30 constraints.")
        return cls(goal, polynomial(objective), symbols, tuple(rows))

    # // Function Name : from_question
    # // Description   : Read a mathematical question with explicit objective and constraint lines.
    # // Input         : cls, question, variables
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    @classmethod
    def from_question(cls, question, variables="x1,x2"):
        """Read a mathematical question with explicit objective and constraint lines."""
        question = QuestionParameters.strip_recommendation_request(
            QuestionParameters.normalize_notation(question)
        )
        match = re.fullmatch(
            r"\s*(minimize|maximize|minimise|maximise)\s+(.+?)\s*(?:subject to|s\.t\.)\s*(.+)",
            question,
            re.I | re.S,
        )
        if not match:
            raise ValueError(
                "Use Minimize/Maximize objective, then Subject to and one constraint per line."
            )
        objective = (
            re.sub(r"^\s*(?:f(?:\([^)]*\))?|z)\s*=\s*", "", match[2], flags=re.I)
            .strip()
            .rstrip(",")
        )
        return cls.parse(
            "min" if match[1].lower().startswith("min") else "max",
            objective,
            match[3].replace(";", "\n"),
            variables,
        )

    # // Function Name : linear
    # // Description   : Classify linear objectives and constraints for future LP methods.
    # // Input         : self
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def linear(self):
        """Classify linear objectives and constraints for future LP methods."""
        return all(
            sp.Poly(e, *self.variables).total_degree() <= 1
            for e in (self.objective, *(c.expression for c in self.constraints))
        )

    # // Function Name : feasible
    # // Description   : Check every original normalized residual at a candidate point.
    # // Input         : self, point, tol
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def feasible(self, point, tol=1e-7):
        """Check every original normalized residual at a candidate point."""
        if len(point) != len(self.variables) or not all(np.isfinite(float(v)) for v in point):
            return False
        sub = dict(zip(self.variables, point))
        return all(
            (
                abs(float(c.expression.subs(sub))) <= tol
                if c.equality
                else float(c.expression.subs(sub)) <= tol
            )
            for c in self.constraints
        )


@dataclass
class GraphicalResult:
    """Candidate evaluations and explicit solution status."""

    status: str
    point: tuple | None
    value: float | None
    candidates: list
    message: str
    region_unbounded: bool | None = None


class GraphicalSolver:
    """Enumerate boundary intersections and stationary candidates; certify linear cases."""

    # // Function Name : solve
    # // Description   : Solve two-variable models, distinguishing certified LP and nonlinear candidates.
    # // Input         : self, problem
    # // Output        : See return value and docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def solve(self, problem):
        """Solve two-variable models, distinguishing certified LP and nonlinear candidates."""
        if len(problem.variables) != 2:
            raise ValueError("Graphical optimization requires exactly two variables.")
        x, y = problem.variables
        f = problem.objective
        if any(
            not c.expression.free_symbols
            and (c.expression != 0 if c.equality else c.expression > 0)
            for c in problem.constraints
        ):
            return GraphicalResult(
                "infeasible", None, None, [], "Contradictory constant constraint.", False
            )
        boundaries = [c.expression for c in problem.constraints if c.expression.free_symbols]
        candidates = []

        # // Function Name : add
        # // Description   : Keep finite real distinct points and record feasibility.
        # // Input         : point, kind
        # // Output        : See return value and docstring.
        # // Author        : Aditya Bhaskar Sanap
        # // Date          : 05/12/2026
        def add(point, kind):
            """Keep finite real distinct points and record feasibility."""
            try:
                p = tuple(float(v) for v in point)
            except (TypeError, ValueError, OverflowError):
                return
            if not all(np.isfinite(p)) or any(
                np.linalg.norm(np.array(p) - r["point"]) < 1e-7 for r in candidates
            ):
                return
            candidates.append(
                dict(
                    point=p,
                    kind=kind,
                    feasible=problem.feasible(p),
                    value=float(f.subs(dict(zip((x, y), p)))),
                )
            )

        # // Function Name : roots
        # // Description   : Collect isolated real symbolic solutions, ignoring parametric families.
        # // Input         : equations, kind
        # // Output        : See return value and docstring.
        # // Author        : Aditya Bhaskar Sanap
        # // Date          : 05/12/2026
        def roots(equations, kind):
            """Collect isolated real symbolic solutions, ignoring parametric families."""
            try:
                solutions = sp.solve(equations, (x, y), dict=True)
            except (NotImplementedError, ValueError):
                return
            for s in solutions:
                if x in s and y in s and not (s[x].free_symbols | s[y].free_symbols):
                    add((s[x], s[y]), kind)

        for a, b in combinations(boundaries, 2):
            roots([a, b], "Boundary intersection")
        linear_constraints = all(
            sp.Poly(c.expression, x, y).total_degree() <= 1 for c in problem.constraints
        )
        region_unbounded = None
        if linear_constraints:
            ub, br, eq, er = [], [], [], []
            for c in problem.constraints:
                row = [float(c.expression.coeff(v)) for v in (x, y)]
                rhs = -float(c.expression.subs({x: 0, y: 0}))
                (eq if c.equality else ub).append(row)
                (er if c.equality else br).append(rhs)

            # // Function Name : lp
            # // Description   : Use HiGHS independently to certify feasibility and recession.
            # // Input         : cost
            # // Output        : See return value and docstring.
            # // Author        : Aditya Bhaskar Sanap
            # // Date          : 05/12/2026
            def lp(cost):
                """Use HiGHS independently to certify feasibility and recession."""
                return linprog(
                    cost,
                    A_ub=ub or None,
                    b_ub=br or None,
                    A_eq=eq or None,
                    b_eq=er or None,
                    bounds=[(None, None)] * 2,
                    method="highs",
                )

            check = lp([0, 0])
            if check.status == 2:
                return GraphicalResult(
                    "infeasible", None, None, candidates, "No feasible region.", False
                )
            if not check.success:
                return GraphicalResult("unknown", None, None, candidates, check.message)
            region_unbounded = any(
                lp(c).status == 3 for c in ([1, 0], [-1, 0], [0, 1], [0, -1])
            )
            if problem.linear():
                cost = np.array([float(f.coeff(v)) for v in (x, y)]) * (
                    1 if problem.goal == "min" else -1
                )
                opt = lp(cost)
                if opt.status == 3:
                    return GraphicalResult(
                        "unbounded",
                        None,
                        None,
                        candidates,
                        "Objective improves without a finite bound.",
                        region_unbounded,
                    )
                if not opt.success:
                    return GraphicalResult(
                        "unknown", None, None, candidates, opt.message, region_unbounded
                    )
                add(opt.x, "LP certificate")
                value = float(f.subs(dict(zip((x, y), opt.x))))
                # Restrict to the optimal face and test its coordinate ranges.
                eq.append(list(cost))
                er.append(float(cost @ opt.x))
                multiple = False
                for axis in ([1, 0], [-1, 0], [0, 1], [0, -1]):
                    other = lp(axis)
                    if other.status == 3 or (
                        other.success and np.linalg.norm(other.x - opt.x) > 1e-7
                    ):
                        multiple = True
                return GraphicalResult(
                    "multiple" if multiple else "optimal",
                    tuple(map(float, opt.x)),
                    value,
                    candidates,
                    "Linear optimum verified independently; corner evaluations shown.",
                    region_unbounded,
                )
            add(check.x, "Feasible witness")
        roots([sp.diff(f, x), sp.diff(f, y)], "Interior stationary point")
        for g in boundaries:
            roots(
                [g, sp.diff(f, x) * sp.diff(g, y) - sp.diff(f, y) * sp.diff(g, x)],
                "Boundary stationary point",
            )
            roots([g, sp.diff(g, x), sp.diff(g, y)], "Singular boundary point")
        valid = [r for r in candidates if r["feasible"]]
        if not valid:
            return GraphicalResult(
                "unknown",
                None,
                None,
                candidates,
                "No isolated feasible candidate found; infeasibility is not proven.",
                region_unbounded,
            )
        # A feasible coordinate ray with a strictly improving unbounded objective
        # is a sufficient certificate, not a general nonlinear recession test.
        t = sp.Symbol("_ray_t", nonnegative=True)
        for row in valid:
            origin = tuple(sp.Rational(str(v)) for v in row["point"])
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                sub = {x: origin[0] + dx * t, y: origin[1] + dy * t}
                if not all(
                    all(
                        v == 0 if c.equality else v <= 0
                        for v in sp.Poly(c.expression.subs(sub), t).all_coeffs()
                    )
                    for c in problem.constraints
                ):
                    continue
                along = sp.Poly(f.subs(sub), t)
                if along.degree() > 0 and (
                    along.LC() < 0 if problem.goal == "min" else along.LC() > 0
                ):
                    return GraphicalResult(
                        "unbounded",
                        None,
                        None,
                        candidates,
                        f"Feasible ray from {origin} in direction {(dx,dy)} proves objective is unbounded.",
                        True,
                    )
        best = (min if problem.goal == "min" else max)(valid, key=lambda r: r["value"])
        status = "candidate"
        # A constant objective or stationary family may be represented by a witness.
        return GraphicalResult(
            status,
            best["point"],
            best["value"],
            candidates,
            "Boundary and stationary candidates evaluated; nonlinear curved or unbounded regions are not globally certified.",
            region_unbounded,
        )
