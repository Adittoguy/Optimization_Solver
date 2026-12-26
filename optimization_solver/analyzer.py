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


# These algorithms support a finite sequence of updates without a tolerance.
# Direct coordinate search still requires a step-size stopping criterion.
BUDGET_METHODS = ("newton_raphson", "bisection", "secant", "golden_section", "interval_halving")


class QuestionParameters:
    """Shared extraction rules for analysis and method recommendation."""

    WORDS = dict(
        zip(
            (
                "zero",
                "one",
                "two",
                "three",
                "four",
                "five",
                "six",
                "seven",
                "eight",
                "nine",
                "ten",
                "eleven",
                "twelve",
                "thirteen",
                "fourteen",
                "fifteen",
                "sixteen",
                "seventeen",
                "eighteen",
                "nineteen",
            ),
            range(20),
        )
    )
    TENS = dict(
        zip(
            ("twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"),
            range(20, 100, 10),
        )
    )

    # // Function Name : iteration_budget
    # // Description   : Extract a numeric or spelled-out iteration count.
    # // Input         : text
    # // Output        : Positive integer candidate, invalid numeric candidate, or None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 27/12/2026
    @classmethod
    def iteration_budget(cls, text):
        words = "|".join(cls.WORDS)
        ones = "|".join(tuple(cls.WORDS)[1:10])
        tens = "|".join(cls.TENS)
        token = rf"(?:{NUM}|(?:{tens})(?:[- ](?:{ones}))?|(?:{words}))"
        patterns = (
            rf"\b(?:max(?:imum)?[\s_]+iterations?|iteration limit|number of iterations)\s*(?:=|of|is|:)?\s*({token})(?![\w.])",
            rf"(?<![\w.])({token})\s+iterations?\b",
        )
        values = []
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.I):
                value = match[1].lower().replace("-", " ")
                if value in cls.WORDS:
                    n = cls.WORDS[value]
                elif value.split()[0] in cls.TENS:
                    parts = value.split()
                    n = cls.TENS[parts[0]] + (cls.WORDS[parts[1]] if len(parts) > 1 else 0)
                else:
                    n = float(match[1])
                    if math.isfinite(n) and n.is_integer():
                        n = int(n)
                values.append(n)
        if len(set(values)) > 1:
            raise ValueError("Conflicting iteration counts; specify one count.")
        return values[0] if values else None

    # // Function Name : extract
    # // Description   : Extract bounds, method controls and initial coordinates.
    # // Input         : text
    # // Output        : Dictionary of supplied parameters
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 27/12/2026
    @classmethod
    def extract(cls, text):
        q = text.replace("−", "-").replace("–", "-").replace("₀", "0")
        p = {}
        m = re.search(r"\[\s*(" + NUM + r")\s*,\s*(" + NUM + r")\s*\]", q, re.I)
        if m:
            p.update(lower=float(m[1]), upper=float(m[2]))
        for key, pattern in {
            "tolerance": r"tolerance|precision|epsilon|ε",
            "delta": r"step size|delta|δ",
            "alpha": r"alpha|α",
            "ratio": r"ratio",
        }.items():
            m = re.search(r"(?:" + pattern + r")\s*(?:=|of|is|:)??\s*(" + NUM + r")", q, re.I)
            if m:
                p[key] = float(m[1])
        count = cls.iteration_budget(q)
        if count is not None:
            p["max_iterations"] = count
        m = re.search(
            r"(?:initial (?:guess|(?:solution )?point)|starting (?:point|at)|\bx_?0\b)"
            r"\s*(?:=|:|of|is)?\s*(\([^)]*\)|" + NUM + r")",
            q,
            re.I,
        )
        if m:
            raw = m[1]
            if raw.startswith("("):
                raw = raw[1:-1].strip()
                # Accept the ordinary textbook scalar notation (x_0 = 0.5).
                assigned = re.fullmatch(r"x_?0\s*=\s*(" + NUM + r")", raw, re.I)
                if assigned:
                    p["initial"] = float(assigned[1])
                else:
                    values = tuple(float(v.strip()) for v in raw.split(","))
                    p["initial"] = values[0] if len(values) == 1 else values
            else:
                p["initial"] = float(raw)
        return p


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
        budget_only = (
            method in BUDGET_METHODS and "max_iterations" in p and "tolerance" not in p
        )
        required += ["delta"] if method in bracket else ([] if budget_only else ["tolerance"])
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
        if budget_only:
            # None means "no tolerance supplied"; no arbitrary convergence threshold.
            result.parameters["tolerance"] = None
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
        # "Maximum iterations" is a stopping control, not maximization.
        intent = re.search(
            r"\b(?:maximi[sz]\w*|minimi[sz]\w*|"
            r"maximum(?!\s+(?:number\s+of\s+)?iterations?\b)|"
            r"minimum(?!\s+(?:number\s+of\s+)?iterations?\b))\b",
            q,
            re.I,
        )
        goal = (
            ("maximize" if intent[0].lower().startswith("max") else "minimize")
            if intent
            else "unknown"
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
                r"\s+(?:over|on|in the interval|using|with|subject to|such that|where|from|starting|initial|find|without|for|performing|after)\b|[,;\n]",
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
        p = QuestionParameters.extract(q)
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
