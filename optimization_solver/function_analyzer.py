"""Conservative symbolic analysis, independent of numerical method selection."""

from dataclasses import dataclass
import math
import sympy as sp
from sympy.calculus.util import continuous_domain
from .expression_parser import ExpressionParser


@dataclass(frozen=True)
class FunctionAnalysis:
    """Mathematical evidence; unknown means no proof was established."""

    expression: str
    goal: str
    variables: tuple
    scope: str
    domain: str
    continuity: str
    differentiability: str
    curvature: str
    unimodality: str
    gradient: tuple
    hessian: tuple
    stationary_points: tuple
    notes: tuple


class FunctionAnalyzer:
    """Analyze parsed objectives without solving or modifying the engine."""

    # // Function Name : analyze
    # // Description   : Establish symbolic properties on the requested scope.
    # // Input         : expression, goal, bounds
    # // Output        : FunctionAnalysis
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def analyze(self, expression, goal="minimize", bounds=None):
        """Return symbolic evidence on a scalar interval or real coordinate space."""
        if goal not in ("minimize", "maximize"):
            raise ValueError("Specify minimize or maximize.")
        f = ExpressionParser().parse(expression)
        xs = tuple(sorted(f.free_symbols, key=lambda x: x.name))
        if not xs:
            raise ValueError("Objective must contain a variable.")
        if len(xs) > 8 or sp.count_ops(f) > 80:
            raise ValueError("Symbolic analysis complexity limit exceeded.")
        if any(
            p.exp.is_number and (p.exp.is_real is not True or abs(p.exp) > 100)
            for p in f.atoms(sp.Pow)
        ):
            raise ValueError("Symbolic analysis exponent limit exceeded.")
        scope = sp.S.Reals
        if bounds is not None:
            if (
                len(xs) != 1
                or len(bounds) != 2
                or not all(math.isfinite(v) for v in bounds)
                or bounds[0] >= bounds[1]
            ):
                raise ValueError("Bounds must be an ordered finite scalar interval.")
            scope = sp.Interval(*[sp.Rational(str(v)) for v in bounds])
        g = tuple(sp.diff(f, x) for x in xs)
        h = tuple(tuple(sp.diff(d, x) for x in xs) for d in g)
        domain = "unknown"
        continuity = differentiability = curvature = unimodality = "unknown"
        stationary = ()
        notes = []
        polynomial = f.is_polynomial(*xs)
        if polynomial:
            domain = "Reals" if len(xs) == 1 else f"Reals^{len(xs)}"
            continuity = "continuous"
            differentiability = "twice differentiable"
        if len(xs) == 1:
            x = xs[0]
            if not polynomial:
                try:
                    dom = continuous_domain(f, x, sp.S.Reals)
                    domain = str(dom)
                    contained = scope.is_subset(dom)
                    if (scope - dom).is_empty is False:
                        contained = False
                    continuity = (
                        "continuous"
                        if contained is True
                        else "not continuous on scope" if contained is False else "unknown"
                    )
                    if (
                        continuity == "continuous"
                        and not f.has(sp.Abs)
                        and not any(
                            d.has(sp.sign, sp.DiracDelta, sp.Piecewise, sp.Derivative)
                            for d in (g[0], h[0][0])
                        )
                    ):
                        if all(
                            scope.is_subset(continuous_domain(d, x, sp.S.Reals)) is True
                            for d in (g[0], h[0][0])
                        ):
                            differentiability = "twice differentiable"
                except (NotImplementedError, ValueError, TypeError):
                    notes.append(
                        "Real domain or derivative continuity could not be established."
                    )
            if differentiability == "twice differentiable":
                try:
                    neg = sp.solveset(h[0][0] < 0, x, domain=scope)
                    pos = sp.solveset(h[0][0] > 0, x, domain=scope)
                    if neg == sp.S.EmptySet and pos == sp.S.EmptySet:
                        curvature = "affine"
                    elif neg == sp.S.EmptySet:
                        curvature = "convex"
                    elif pos == sp.S.EmptySet:
                        curvature = "concave"
                    elif neg.is_empty is False and pos.is_empty is False:
                        curvature = "neither convex nor concave"
                except (NotImplementedError, ValueError, TypeError):
                    pass
                # Only finite, completely resolved stationary sets are reported.
                try:
                    roots = sp.solveset(g[0], x, domain=scope)
                    if isinstance(roots, sp.FiniteSet):
                        stationary = tuple(str(v) for v in roots)
                    elif roots != sp.S.EmptySet:
                        notes.append("Stationary set is infinite or unresolved.")
                    if isinstance(roots, sp.FiniteSet) or roots == sp.S.EmptySet:
                        cuts = (
                            [scope.inf]
                            + sorted(
                                [v for v in roots if v != scope.inf and v != scope.sup],
                                key=lambda v: float(v),
                            )
                            + [scope.sup]
                        )
                        signs = []
                        for a, b in zip(cuts, cuts[1:]):
                            t = (
                                0
                                if a == -sp.oo and b == sp.oo
                                else (
                                    b - 1
                                    if a == -sp.oo
                                    else a + 1 if b == sp.oo else (a + b) / 2
                                )
                            )
                            v = g[0].subs(x, t) * (1 if goal == "minimize" else -1)
                            signs.append(-1 if v.is_negative else 1 if v.is_positive else 0)
                        if signs and 0 not in signs:
                            changes = sum(a != b for a, b in zip(signs, signs[1:]))
                            if signs == sorted(signs):
                                unimodality = "unimodal (monotone allowed)"
                            elif changes > 1:
                                unimodality = "not unimodal"
                            else:
                                unimodality = "not unimodal for requested goal"
                except (NotImplementedError, ValueError, TypeError):
                    pass
        elif polynomial and all(not v.free_symbols for row in h for v in row):
            matrix = sp.Matrix(h)
            if matrix.is_zero_matrix:
                curvature = "affine"
            elif matrix.is_positive_semidefinite is True:
                curvature = "convex"
            elif matrix.is_negative_semidefinite is True:
                curvature = "concave"
            elif (
                matrix.is_positive_semidefinite is False
                and matrix.is_negative_semidefinite is False
            ):
                curvature = "neither convex nor concave"
            try:
                roots = sp.linsolve(g, xs)
                if isinstance(roots, sp.FiniteSet) and all(
                    not v.free_symbols for row in roots for v in row
                ):
                    stationary = tuple(str(row) for row in roots)
            except (ValueError, NotImplementedError):
                pass
        notes.append(
            "Analysis concerns the parsed expression; algebraic cancellation may hide original domain exclusions."
        )
        notes.append(
            "Unknown properties are not evidence of suitability; stationary points are not automatically optima."
        )
        return FunctionAnalysis(
            str(f),
            goal,
            tuple(x.name for x in xs),
            str(scope) if len(xs) == 1 else f"Reals^{len(xs)}",
            domain,
            continuity,
            differentiability,
            curvature,
            unimodality,
            tuple(map(str, g)),
            tuple(tuple(map(str, row)) for row in h),
            stationary,
            tuple(notes),
        )
