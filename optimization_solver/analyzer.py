"""Rule-based question analysis and method selection; no network or LLM required."""

from dataclasses import dataclass, field
import re
import math
from .expression_parser import ExpressionParser

NUM = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?"
ALIASES = {
    "fixed_bracketing": r"fixed(?: search)? interval|fixed bracketing",
    "variable_bracketing": r"variable(?: search)? interval|variable bracketing",
    "golden_section": r"golden section(?: search)?",
    "interval_halving": r"interval halving",
    "newton_raphson": r"newton[ -]raphson",
    "bisection": r"bisection",
    "secant": r"secant",
    "univariate_search": r"univariate search",
    "hooke_jeeves": r"hooke[ -]jeeves",
}


@dataclass
class AnalysisResult:
    """Structured request; ready is false whenever clarification is required."""

    expression: str
    goal: str
    variables: tuple
    method: str | None
    parameters: dict = field(default_factory=dict)
    missing: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    constraints: list = field(default_factory=list)
    derivatives: dict = field(default_factory=dict)
    reason: str = ""

    # // ////////////////////////////////////////////////////////////
    # // Function Name   : ready
    # // Description     : Return whether the request is ready for dispatch.
    # // Input           : self
    # // Output          : See docstring.
    # // Author          : Aditya Bhaskar Sanap
    # // Date            : 01/12/2026
    # // ////////////////////////////////////////////////////////////
    @property
    def ready(self):
        """Return whether the request is ready for dispatch."""
        return bool(self.method and not self.missing)


class MethodSelector:
    """Choose a method and check its necessary input conditions."""

    # // ////////////////////////////////////////////////////////////
    # // Function Name   : select
    # // Description     : Populate selection, required parameters and mathematical checks.
    # // Input           : self, result, parser, expr, requested, bracket_only, derivative_free
    # // Output          : See docstring.
    # // Author          : Aditya Bhaskar Sanap
    # // Date            : 01/12/2026
    # // ////////////////////////////////////////////////////////////
    def select(self, result, parser, expr, requested, bracket_only, derivative_free):
        """Populate selection, required parameters and mathematical checks."""
        p = result.parameters
        n = len(result.variables)
        direct = ("hooke_jeeves", "univariate_search")
        bracket = ("fixed_bracketing", "variable_bracketing")
        bounded = bracket + ("golden_section", "interval_halving", "bisection", "secant")
        sign_ok = False
        newton_ok = False
        if n == 1:
            s = next(iter(expr.free_symbols))
            d = parser.derivative(expr, s)
            dd = parser.derivative(expr, s, 2)
            result.derivatives = {"first": str(d), "second": str(dd)}
            sign = -1 if result.goal == "maximize" else 1
            try:
                a, b = p["lower"], p["upper"]
                ga, gb = [sign * parser.evaluate(d, {s.name: x}) for x in (a, b)]
                sign_ok = a < b and ga <= 0 <= gb and ga != gb
            except (KeyError, ValueError, TypeError):
                pass
            try:
                x = p["initial"]
                newton_ok = sign * parser.evaluate(dd, {s.name: x}) > 0
                parser.evaluate(d, {s.name: x})
            except (KeyError, ValueError, TypeError):
                pass
        if requested:
            method, reason = requested, "Explicit method request."
        elif n > 1:
            method, reason = "hooke_jeeves", "Multiple variables require direct search."
        elif bracket_only:
            method, reason = (
                "variable_bracketing" if "ratio" in p else "fixed_bracketing"
            ), "Locate a promising interval."
        elif "lower" in p and "upper" in p:
            method = "bisection" if sign_ok and not derivative_free else "golden_section"
            reason = (
                "Valid derivative bracket."
                if method == "bisection"
                else "Bounded derivative-free search; assumes unimodality."
            )
        elif newton_ok and not derivative_free:
            method, reason = "newton_raphson", "Initial point has suitable curvature."
        elif "initial" in p:
            method, reason = "univariate_search", "Direct search from initial point."
        else:
            method, reason = "golden_section", "Default bounded search; interval required."
        result.method, result.reason = method, reason
        if n != 1 and method not in direct:
            result.missing.append("Select a multivariable method.")
        required = ["lower", "upper"] if method in bounded else ["initial"]
        required += ["delta"] if method in bracket else ["tolerance"]
        if method in direct:
            required += ["alpha", "delta"]
        for key in required:
            if key not in p:
                result.missing.append(key)
        if (
            method in ("bisection", "secant")
            and all(k in p for k in ("lower", "upper"))
            and not sign_ok
        ):
            result.missing.append(
                "Valid negative-to-positive derivative bracket for transformed objective."
            )
        if method == "newton_raphson" and "initial" in p and not newton_ok:
            result.missing.append(
                "Initial point with finite derivatives and positive transformed curvature."
            )
        if "lower" in p and "upper" in p and p["lower"] >= p["upper"]:
            result.missing.append("Ordered bounds (lower < upper).")
        for k in ("tolerance", "alpha", "delta", "ratio", "max_iterations"):
            if k in p and (not math.isfinite(p[k]) or p[k] <= 0):
                result.missing.append("Positive finite " + k)
        if "max_iterations" in p and type(p["max_iterations"]) is not int:
            result.missing.append("Integer iteration limit.")
        if "ratio" in p and p["ratio"] <= 1:
            result.missing.append("Ratio greater than one.")
        if "initial" in p:
            v = p["initial"]
            count = len(v) if isinstance(v, tuple) else 1
            if count != n:
                result.missing.append("Initial coordinates matching variables.")
        if method not in bounded and "lower" in p:
            result.missing.append("Selected method does not enforce bounds.")
        if derivative_free and method in ("newton_raphson", "bisection", "secant"):
            result.missing.append("Derivative-free method required.")
        if method in bounded and n == 1 and all(k in p for k in ("lower", "upper")):
            try:
                for x in (p["lower"], p["upper"]):
                    parser.evaluate(expr, {result.variables[0]: x})
            except ValueError:
                result.missing.append("Finite objective at interval endpoints.")
        allowed = (
            set(required)
            | {"max_iterations"}
            | ({"ratio"} if method == "variable_bracketing" else set())
        )
        extra = set(p) - allowed
        if extra:
            result.warnings.append("Unused parameters: " + ", ".join(sorted(extra)))
        result.parameters = {k: v for k, v in p.items() if k in allowed}
        if method in bounded:
            result.warnings.append(
                "Local search; interval interior validity and unimodality are not proven."
            )


class OptimizationAnalyzer:
    """Extract supported English question patterns into a validated request."""

    # // ////////////////////////////////////////////////////////////
    # // Function Name   : analyze
    # // Description     : Return analysis without executing an optimization algorithm.
    # // Input           : self, question
    # // Output          : See docstring.
    # // Author          : Aditya Bhaskar Sanap
    # // Date            : 01/12/2026
    # // ////////////////////////////////////////////////////////////
    def analyze(self, question, *, method_override=None):
        """Return analysis without executing an optimization algorithm."""
        if not isinstance(question, str) or not question.strip():
            raise ValueError("Enter a mathematical question.")
        q = (
            question.strip()
            .replace("−", "-")
            .replace("–", "-")
            .replace("×", "*")
            .replace("÷", "/")
            .replace("²", "**2")
            .replace("³", "**3")
            .replace("π", "pi")
            .replace("^", "**")
        )
        goal = (
            "maximize"
            if re.search(r"\bmaximi[sz]|\bmaximum\b", q, re.I)
            else "minimize" if re.search(r"\bminimi[sz]|\bminimum\b", q, re.I) else "unknown"
        )
        start = re.search(
            r"\b(?:minimi[sz]e|maximi[sz]e)\s+(?:the\s+)?(?:function\s+)?", q, re.I
        )
        eq = re.search(r"\b(?:f|g|h)\s*\([^)]*\)\s*=\s*", q, re.I)
        if not (start or eq):
            raise ValueError(
                "Use Minimize/Maximize followed by an expression or f(x) = expression."
            )
        tail = q[(eq or start).end() :]
        source = (
            re.split(
                r"\s+(?:over|on|in the interval|using|with|subject to|such that|where|from|starting|initial|find|without|for)\b|[,;\n]",
                tail,
                maxsplit=1,
                flags=re.I,
            )[0]
            .strip()
            .rstrip(".")
        )
        source = re.sub(r"(?<=\d)\s*(?=(?![eE][+-]?\d)[A-Za-z(])", "*", source)
        source = re.sub(r"(?<=\))\s*(?=[A-Za-z(\d])", "*", source)
        parser = ExpressionParser()
        expr = parser.parse(source)
        variables = tuple(sorted(s.name for s in expr.free_symbols))
        if not variables:
            raise ValueError("Objective must contain a variable.")
        p = {}
        m = re.search(r"\[\s*(" + NUM + r")\s*,\s*(" + NUM + r")\s*\]", q, re.I)
        if m:
            p.update(lower=float(m[1]), upper=float(m[2]))
        for key, pattern in {
            "tolerance": r"tolerance|precision|epsilon|ε",
            "delta": r"step size|delta|δ",
            "alpha": r"alpha|α",
            "ratio": r"ratio",
            "max_iterations": r"max(?:imum)? iterations",
        }.items():
            m = re.search(r"(?:" + pattern + r")\s*(?:=|of|is|:)??\s*(" + NUM + r")", q, re.I)
            if m:
                v = float(m[1])
                p[key] = int(v) if key == "max_iterations" and v.is_integer() else v
        m = re.search(
            r"(?:initial (?:guess|point)|starting (?:point|at)|x_?0)\s*(?:=|:|of)?\s*(\([^)]*\)|"
            + NUM
            + r")",
            q,
            re.I,
        )
        if m:
            p["initial"] = (
                tuple(float(v.strip()) for v in m[1][1:-1].split(","))
                if m[1].startswith("(")
                else float(m[1])
            )
        methods = [k for k, v in ALIASES.items() if re.search(r"\b(?:" + v + r")\b", q, re.I)]
        r = AnalysisResult(source, goal, variables, None, p)
        if goal == "unknown":
            r.missing.append("Specify minimize or maximize.")
        if len(methods) > 1:
            r.missing.append("Choose one requested method.")
        if re.search(r"subject to|such that|[<>≤≥]", q, re.I):
            r.constraints.append(q)
            r.missing.append("General constraints are not supported by current solvers.")
        if method_override is not None and method_override not in ALIASES:
            raise ValueError("Unknown method override.")
        MethodSelector().select(
            r,
            parser,
            expr,
            method_override or (methods[0] if methods else None),
            bool(re.search(r"bracket|promising interval", q, re.I)),
            bool(re.search(r"derivative.free|without derivatives", q, re.I)),
        )
        return r
