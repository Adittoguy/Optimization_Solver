"""Chapter 3 analytical direction and steepest descent engine."""

import math
import sympy as sp
from mpmath.libmp.libhyper import NoConvergence
from ..expression_parser import ExpressionParser


class GradientProblem:
    """Continuous polynomial objectives with symbolic analytical line search."""

    # // Function Name : __init__
    # // Description   : Parse an objective in x1 through xn, retaining exact decimal coefficients.
    # // Input         : self, source, dimension
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def __init__(self, source, dimension, names=None):
        """Parse an objective in x1 through xn, retaining exact decimal coefficients."""
        if not 1 <= dimension <= 10:
            raise ValueError("Use 1–10 coordinates.")
        names = (
            tuple(names) if names is not None else tuple(f"x{i+1}" for i in range(dimension))
        )
        if (
            len(names) != dimension
            or len(set(names)) != dimension
            or any(name in ("pi", "e", "alpha") for name in names)
        ):
            raise ValueError("Provide distinct decision variables matching the initial point.")
        self.variables = tuple(sp.Symbol(name, real=True) for name in names)
        expr = ExpressionParser().parse(source)
        self.expression = expr.xreplace({v: sp.Rational(str(v)) for v in expr.atoms(sp.Float)})
        if self.expression.free_symbols.difference(self.variables):
            raise ValueError(
                "Use only the declared decision variables matching the point dimension."
            )
        if not self.expression.is_polynomial(*self.variables):
            raise ValueError(
                "This batch supports polynomial objectives for analytical line search."
            )
        if sp.Poly(self.expression, *self.variables).total_degree() > 6:
            raise ValueError("Polynomial degree must not exceed six.")
        self.gradient = sp.Matrix([sp.diff(self.expression, v) for v in self.variables])
        self.alpha = sp.Symbol("alpha", real=True)

    # // Function Name : vector
    # // Description   : Validate and convert coordinates to exact real rationals.
    # // Input         : self, values
    # // Output        : Computed result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def vector(self, values):
        """Validate and convert coordinates to exact real rationals."""
        if len(values) != len(self.variables):
            raise ValueError("Coordinate dimensions do not match.")
        if not all(math.isfinite(float(v)) for v in values):
            raise ValueError("Coordinates must be finite.")
        return sp.Matrix(
            [sp.Rational(str(v)) if not isinstance(v, sp.Basic) else v for v in values]
        )

    # // Function Name : value
    # // Description   : Evaluate the objective at a point.
    # // Input         : self, point
    # // Output        : Computed result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def value(self, point):
        """Evaluate the objective at a point."""
        return self.expression.subs(dict(zip(self.variables, point)))

    # // Function Name : direction
    # // Description   : Calculate gradient and signed directional derivative.
    # // Input         : self, point, direction
    # // Output        : Computed result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def direction(self, point, direction):
        """Calculate gradient and signed directional derivative."""
        x, d = self.vector(point), self.vector(direction)
        c = self.gradient.subs(dict(zip(self.variables, x)))
        return c, c.dot(d)

    # // Function Name : line_search
    # // Description   : Find the best positive stationary minimum on an unbounded positive ray.
    # // Input         : self, point, direction
    # // Output        : Computed result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def line_search(self, point, direction):
        """Find the best positive stationary minimum on an unbounded positive ray."""
        x, d = self.vector(point), self.vector(direction)
        c, dot = self.direction(x, d)
        if float(dot) >= 0:
            raise ValueError("Strict descent condition is not satisfied.")
        coordinates = x + self.alpha * d
        phi = sp.expand(
            self.expression.subs(dict(zip(self.variables, coordinates)), simultaneous=True)
        )
        first = sp.diff(phi, self.alpha)
        second = sp.diff(first, self.alpha)
        poly = sp.Poly(phi, self.alpha)
        if float(poly.LC()) < 0:
            raise ValueError("Objective is unbounded below along the positive ray.")
        derivative = sp.Poly(first, self.alpha)
        try:
            roots = (
                sp.solve(first, self.alpha)
                if derivative.degree() <= 2
                else derivative.nroots(maxsteps=200)
            )
        except NoConvergence as exc:
            raise ValueError(
                "Analytical line-search roots could not be resolved numerically."
            ) from exc
        candidates = []
        for root in roots:
            z = complex(root.evalf())
            if abs(z.imag) > 1e-9 or z.real <= 0:
                continue
            a = root if root.is_real is True else sp.Float(z.real)
            curvature = second.subs(self.alpha, a)
            if float(curvature) > 0 and float(phi.subs(self.alpha, a)) < float(
                phi.subs(self.alpha, 0)
            ):
                candidates.append(a)
        if not candidates:
            raise ValueError(
                "No improving positive stationary point with positive curvature found."
            )
        a = min(candidates, key=lambda v: float(phi.subs(self.alpha, v)))
        updated = x + a * d
        return dict(
            coordinates=coordinates,
            phi=phi,
            first=first,
            second=second,
            alpha=a,
            curvature=second.subs(self.alpha, a),
            residual=first.subs(self.alpha, a),
            updated=updated,
            value=self.value(updated),
        )

    # // Function Name : stationary_message
    # // Description   : Distinguish gradient stopping from minimum certification.
    # // Input         : self, point
    # // Output        : Stop explanation
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def stationary_message(self, point):
        """Explain the gradient stop without certifying a nonminimum."""
        h = sp.hessian(self.expression, self.variables).subs(dict(zip(self.variables, point)))
        if h.is_positive_semidefinite is False:
            return "Gradient accuracy satisfied, but negative curvature rules out a local minimum at this point."
        return "Gradient accuracy satisfied; stationary candidate, not a certified minimum."

    # // Function Name : steepest
    # // Description   : Execute textbook steps 1–6; return every update and explicit stop status.
    # // Input         : self, point, epsilon, max_iterations
    # // Output        : Computed result
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def steepest(self, point, epsilon=0.09, max_iterations=100):
        """Execute textbook steps 1–6; return every update and explicit stop status."""
        if (
            epsilon is not None and (not math.isfinite(epsilon) or epsilon <= 0)
        ) or not 1 <= max_iterations <= 100:
            raise ValueError("Positive accuracy and 1–100 iterations required.")
        x = self.vector(point)
        rows = []
        for k in range(max_iterations + 1):
            c = self.gradient.subs(dict(zip(self.variables, x)))
            norm = math.sqrt(float(c.dot(c)))
            if norm == 0 if epsilon is None else norm <= epsilon:
                return dict(
                    rows=rows,
                    point=x,
                    value=self.value(x),
                    norm=norm,
                    converged=True,
                    message=(
                        self.stationary_message(x).replace(
                            "Gradient accuracy satisfied", "Exact stationarity reached"
                        )
                        if epsilon is None
                        else self.stationary_message(x)
                    ),
                )
            if k == max_iterations:
                break
            d = -c
            try:
                line = self.line_search(x, d)
            except (ValueError, ArithmeticError) as exc:
                return dict(
                    rows=rows,
                    point=x,
                    value=self.value(x),
                    norm=norm,
                    converged=False,
                    message=str(exc),
                )
            rows.append(dict(k=k, point=x, gradient=c, norm=norm, direction=d, **line))
            x = line["updated"]
            # Avoid growth of symbolic algebraic expressions in higher-degree problems.
            if any(not v.is_Rational for v in x):
                x = self.vector([float(v) for v in x])
        return dict(
            rows=rows,
            point=x,
            value=self.value(x),
            norm=norm,
            converged=False,
            message=(
                f"Completed {max_iterations} requested updates. No tolerance was specified."
                if epsilon is None
                else "Iteration limit reached."
            ),
        )

    # // Function Name : conjugate
    # // Description   : Execute Fletcher–Reeves recurrence and analytical line search.
    # // Input         : self, point, epsilon, max_iterations
    # // Output        : Iteration records and stop status
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 05/12/2026
    def conjugate(self, point, epsilon=0.09, max_iterations=100):
        """Execute Chapter 3 Fletcher–Reeves steps 1–8 without silent restarts."""
        if (
            epsilon is not None and (not math.isfinite(epsilon) or epsilon <= 0)
        ) or not 1 <= max_iterations <= 100:
            raise ValueError("Positive accuracy and 1–100 iterations required.")
        x = self.vector(point)
        rows = []
        previous_c = previous_d = None
        for k in range(max_iterations + 1):
            c = self.gradient.subs(dict(zip(self.variables, x)))
            norm = math.sqrt(float(c.dot(c)))
            result = dict(
                rows=rows,
                point=x,
                value=self.value(x),
                norm=norm,
                converged=(norm == 0 if epsilon is None else norm <= epsilon),
            )
            if norm == 0 if epsilon is None else norm <= epsilon:
                return dict(
                    result,
                    message=(
                        self.stationary_message(x).replace(
                            "Gradient accuracy satisfied", "Exact stationarity reached"
                        )
                        if epsilon is None
                        else self.stationary_message(x)
                    ),
                )
            if k == max_iterations:
                return dict(
                    result,
                    message=(
                        f"Completed {max_iterations} requested updates. No tolerance was specified."
                        if epsilon is None
                        else "Iteration limit reached."
                    ),
                )
            beta = sp.S.Zero if k == 0 else c.dot(c) / previous_c.dot(previous_c)
            d = -c if k == 0 else -c + beta * previous_d
            try:
                line = self.line_search(x, d)
            except (ValueError, ArithmeticError) as exc:
                return dict(result, message=str(exc))
            rows.append(
                dict(k=k, point=x, gradient=c, norm=norm, direction=d, beta=beta, **line)
            )
            previous_c, previous_d = c, d
            x = line["updated"]
            if any(not v.is_Rational for v in x):
                x = self.vector([float(v) for v in x])
        return result
