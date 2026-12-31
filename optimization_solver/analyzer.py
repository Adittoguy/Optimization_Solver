"""Rule-based question analysis and method selection; no network or LLM required."""

from dataclasses import dataclass, field
import re
import math
from .expression_parser import ExpressionParser
from .method_intent import ALIASES, MethodIntent

NUM = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?"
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

    # // Function Name : normalize_notation
    # // Description   : Normalize common copied mathematical notation without interpreting arbitrary LaTeX.
    # // Author        : Aditya Bhaskar Sanap
    @staticmethod
    def normalize_notation(text):
        text = text.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
        text = text.replace("−", "-").replace("–", "-").replace("×", "*").replace("÷", "/")
        # Remove paired math delimiters, not ordinary mathematical parentheses or brackets.
        text = re.sub(r"\\\((.*?)\\\)", r"\1", text, flags=re.S)
        text = re.sub(r"\\\[(.*?)\\\]", r"\1", text, flags=re.S)
        text = re.sub(r"\\(?:left|right)(?=\s*[\[\]()])", "", text)
        # Recognize only spacing commands and simple connecting words, not arbitrary
        # LaTeX text or mathematical commands that could change a model.
        text = re.sub(r"\\(?:quad|qquad)(?![A-Za-z])", " ", text)
        text = re.sub(r"\\text\{\s*(for|where|subject to)\s*\}", r" \1 ", text, flags=re.I)
        # x_1 and x_{1} are standard representations of x1. Keep other names intact.
        text = re.sub(
            r"(?<![A-Za-z_])x_(?:\{(\d+)\}|(\d+))(?![A-Za-z0-9_])",
            lambda m: "x" + (m[1] or m[2]),
            text,
        )
        text = re.sub(r"\^\{([+-]?\d+)\}", r"^(\1)", text)
        # Expand only brace-delimited fractions, innermost first. Unknown/malformed
        # commands remain intact so the existing expression parser rejects them.
        fraction = re.compile(r"\\(?:frac|dfrac|tfrac)\s*\{([^{}]+)\}\s*\{([^{}]+)\}")
        for _ in range(32):
            text, count = fraction.subn(r"((\1)/(\2))", text)
            if not count:
                break
        commands = {
            "cdot": "*",
            "times": "*",
            "div": "/",
            "epsilon": "ε",
            "varepsilon": "ε",
            "alpha": "α",
            "delta": "δ",
            "le": "<=",
            "leq": "<=",
            "ge": ">=",
            "geq": ">=",
            "lt": "<",
            "gt": ">",
            "in": "∈",
            "notin": "∉",
            "ne": "≠",
            "neq": "≠",
            "leqslant": "<=",
            "geqslant": ">=",
        }
        return re.sub(
            r"\\([A-Za-z]+)",
            lambda m: commands.get(m[1], m[0]),
            text,
        )

    # // Function Name : strip_recommendation_request
    # // Description   : Remove only a standalone trailing request for method recommendations.
    # // Author        : Aditya Bhaskar Sanap
    @staticmethod
    def strip_recommendation_request(text):
        return re.sub(
            r"(?:[.?!;]\s*|,\s*|\s+)(?:please\s+)?recommend\s+"
            r"(?:the\s+)?(?:(?:most\s+suitable|best|suitable|appropriate)\s+)?"
            r"(?:optimization\s+)?methods?(?:\s+for\s+this\s+(?:question|problem))?\s*[.?!]?\s*$",
            "",
            text,
            flags=re.I,
        ).strip()

    # // Function Name : iteration_budget
    # // Description   : Extract a numeric or spelled-out iteration count.
    # // Input         : text
    # // Output        : Positive integer candidate, invalid numeric candidate, or None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 27/12/2026
    @classmethod
    def iteration_budget(cls, text):
        text = cls.normalize_notation(text)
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

    # // Function Name : relative_tolerance
    # // Description   : Identify percentage accuracy, a relative interval-width control.
    # // Author        : Aditya Bhaskar Sanap
    @staticmethod
    def relative_tolerance(text):
        text = QuestionParameters.normalize_notation(text)
        return bool(
            re.search(
                r"(?:tolerance|precision|accuracy|epsilon|ε)\s*(?:=|of|is|:)?\s*"
                + NUM
                + r"\s*%",
                text,
                re.I,
            )
        )

    # // Function Name : secant_guesses
    # // Description   : Recognize two explicitly supplied scalar starting guesses.
    # // Author        : Aditya Bhaskar Sanap
    @classmethod
    def secant_guesses(cls, text):
        q = cls.normalize_notation(text)
        variables = cls.declared_variables(q)
        if len(variables) > 1:
            return None
        name = re.escape(variables[0] if variables else "x")
        match = re.search(
            rf"\b(?:initial|starting)\s+(?:trial\s+)?(?:guesses|points)\s*(?:are|of|:)?\s*"
            rf"\(?\s*{name}(?:0|_0|_\{{0\}})\s*=\s*({NUM})\s*\)?\s*(?:,\s*(?:and\s+)?|and\s+)"
            rf"\(?\s*{name}(?:1|_1|_\{{1\}})\s*=\s*({NUM})(?![\w.])\s*\)?",
            q,
            re.I,
        )
        if not match:
            return None
        bounds = tuple(sorted(map(float, match.groups())))
        if not all(map(math.isfinite, bounds)) or bounds[0] == bounds[1]:
            raise ValueError("Two distinct finite starting guesses are required.")
        return bounds

    # // Function Name : has_restrictions
    # // Description   : Identify explicit restrictions before numerical interpretation.
    # // Author        : Aditya Bhaskar Sanap
    @classmethod
    def has_restrictions(cls, text):
        return bool(
            re.search(
                r"subject\s+to|such\s+that|\bdomain\b|[<>≤≥≠∈∉]|!=|"
                r"\b(?:for|where)\s+[A-Za-z][A-Za-z0-9_]*\s*(?:=|"
                r"(?:is|must\s+be)\s+(?:nonnegative|non-negative|positive|negative|integer|an?\s+integer)\b)",
                cls.normalize_notation(text),
                re.I,
            )
        )

    # // Function Name : scalar_domain
    # // Description   : Parse only explicit numeric bounds on one declared scalar;
    # //                 reject unrecognized or additional restrictions.
    # // Author        : Aditya Bhaskar Sanap
    @classmethod
    def scalar_domain(cls, text, variable):
        q = cls.strip_recommendation_request(cls.normalize_notation(text))
        q = q.replace("≤", "<=").replace("≥", ">=")
        name = re.escape(variable)
        marker = (
            r"(?:\b(?:for|where|subject\s+to|such\s+that|domain(?:\s+is)?)\s*:?[ \t\n]+|[,;]\s*)"
            rf"(?=(?:{name}|{NUM})\s*[<>])"
        )
        end = (
            r"(?=$|[,;.]?\s+(?:and\s+)?(?:using|use|by|via|with|"
            r"over|on|between|in the interval|starting|initial|from|"
            r"performing|for\s+\d+|tolerance|accuracy|precision|maximum|recommend)\b)"
        )
        match = re.search(marker + r"(.+?)" + end, q, re.I | re.S)
        if not match:
            raise ValueError(
                "Only explicitly stated numeric bounds on one variable can be enforced here."
            )
        clause = match[1].strip().rstrip(",;.").strip()
        remainder = q[: match.start()] + " " + q[match.end() :]
        if cls.has_restrictions(remainder) or re.search(
            rf"(?<![\w]){name}\s*(?:=|!=|≠)", remainder
        ):
            raise ValueError(
                "Additional restrictions cannot be enforced by this scalar solver."
            )
        terms = []
        reverse = {"<": ">", "<=": ">=", ">": "<", ">=": "<="}
        for condition in re.split(r"\s+and\s+|\s*,\s*", clause, flags=re.I):
            parts = re.split(r"\s*(<=|>=|<|>)\s*", condition.strip())
            if len(parts) not in (3, 5):
                raise ValueError("Use explicit numeric inequalities on the decision variable.")
            for i in range(0, len(parts) - 2, 2):
                left, op, right = parts[i : i + 3]
                if left == variable and re.fullmatch(NUM, right, re.I):
                    value = float(right)
                elif right == variable and re.fullmatch(NUM, left, re.I):
                    value, op = float(left), reverse[op]
                else:
                    raise ValueError(
                        "Only numeric bounds on the decision variable are supported."
                    )
                if not math.isfinite(value):
                    raise ValueError("Domain bounds must be finite numbers.")
                terms.append((op, value))
        if not terms:
            raise ValueError("No supported scalar domain was supplied.")
        return tuple(terms)

    # // Function Name : domain_contains_interval
    # // Description   : Prove the entire finite closed search interval satisfies all declared bounds.
    # // Author        : Aditya Bhaskar Sanap
    @staticmethod
    def domain_contains_interval(domain, lower, upper):
        if not all(map(math.isfinite, (lower, upper))) or lower >= upper:
            return False
        tests = {
            "<": lambda v, b: v < b,
            "<=": lambda v, b: v <= b,
            ">": lambda v, b: v > b,
            ">=": lambda v, b: v >= b,
        }
        return all(tests[op](x, bound) for op, bound in domain for x in (lower, upper))

    # // Function Name : extract
    # // Description   : Extract bounds, method controls and initial coordinates.
    # // Input         : text
    # // Output        : Dictionary of supplied parameters
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 27/12/2026
    @classmethod
    def extract(cls, text):
        q = cls.normalize_notation(text)
        p = {}
        interval_patterns = (
            rf"\[\s*({NUM})\s*,\s*({NUM})\s*\]",
            rf"(?:interval|over)\s*(?:=|of|is|:)?\s*\(\s*({NUM})\s*,\s*({NUM})\s*\)",
            rf"\bbetween\s+({NUM})\s+and\s+({NUM})\b",
        )
        intervals = {
            (float(m[1]), float(m[2]))
            for pattern in interval_patterns
            for m in re.finditer(pattern, q, re.I)
        }
        guesses = cls.secant_guesses(q)
        if guesses is not None:
            intervals.add(guesses)
        if len(intervals) > 1:
            raise ValueError("Conflicting search intervals; specify one interval.")
        if intervals:
            p["lower"], p["upper"] = intervals.pop()
            if not all(math.isfinite(p[k]) for k in ("lower", "upper")):
                raise ValueError("Search bounds must be finite.")
        # A bracketing increment is delta; a coordinate-search starting step is alpha.
        # Distinguish a generic step size from an explicit reduction.
        direct = bool(
            set(MethodIntent.requests(q, 2)) & {"hooke_jeeves", "univariate_search"}
        ) or (
            not intervals
            and "lower" not in p
            and bool(
                re.search(
                    r"initial (?:point|guess)|starting (?:from|point|at)|\bx_?0\b", q, re.I
                )
            )
        )
        patterns = {
            "tolerance": r"tolerance|precision|accuracy|epsilon|ε",
            "delta": r"step[ -](?:size[ -])?(?:increment|reduction|decrement|update(?: parameter)?)|delta|δ",
            "alpha": r"alpha|α",
            "ratio": r"ratio",
        }
        step_key = "alpha" if direct else "delta"
        patterns[
            step_key
        ] += r"|(?:initial\s+)?step[ -]size(?!\s+(?:increment|reduction|decrement|update))"
        for key, pattern in patterns.items():
            found = {
                float(m[1])
                for m in re.finditer(
                    r"(?<![\w])(?:" + pattern + r")\s*(?:=|of|is|:)?\s*(" + NUM + r")",
                    q,
                    re.I,
                )
            }
            if len(found) > 1:
                raise ValueError(f"Conflicting {key} values; specify one value.")
            if found:
                p[key] = found.pop()
                if key == "tolerance" and cls.relative_tolerance(q):
                    p[key] /= 100
        count = cls.iteration_budget(q)
        if count is not None:
            p["max_iterations"] = count
        m = re.search(
            r"(?:initial (?:guess|(?:solution )?point|solution)|starting (?:point|at|from)|start(?:ing)? from|\bx_?0\b)"
            r"\s*(?:=|:|of|is)?\s*(\([^)]*\)|" + NUM + r")",
            q,
            re.I,
        )
        if m and guesses is None:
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
        # The numerical engine uses sorted variable names. Respect the order explicitly
        # declared in f(v,d) when assigning an initial tuple.
        declared = cls.declared_variables(q)
        if len(declared) > 1 and isinstance(p.get("initial"), tuple):
            if len(p["initial"]) == len(declared):
                by_name = dict(zip(declared, p["initial"]))
                p["initial"] = tuple(by_name[name] for name in sorted(declared))
        return p

    # // Function Name : declared_variables
    # // Description   : Read explicit function argument names in the supplied order.
    # // Author        : Aditya Bhaskar Sanap
    @staticmethod
    def declared_variables(text):
        text = QuestionParameters.normalize_notation(text)
        match = re.search(r"\b[A-Za-z]\s*\(([^)]*)\)\s*=(?!=)", text, re.I)
        if not match:
            return ()
        names = tuple(name.strip() for name in match[1].split(","))
        if not all(re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,31}", name) for name in names):
            return ()
        if len(set(names)) != len(names):
            raise ValueError("Function arguments must be distinct.")
        return names

    # // Function Name : normalize_expression
    # // Description   : Expand unambiguous implicit products of explicitly declared variables.
    # // Author        : Aditya Bhaskar Sanap
    @classmethod
    def normalize_expression(cls, source, declared=()):
        source = cls.normalize_notation(source)
        source = re.sub(r"(?<=\d)\s*(?=(?![eE][+-]?\d)[A-Za-z(])", "*", source)
        # Do not split the digit suffix of a variable or scientific notation.
        source = re.sub(r"(?<=\))\s*(?=[A-Za-z(\d])", "*", source)
        if len(declared) > 1:
            names = sorted(declared, key=lambda name: (-len(name), name))
            alternatives = "|".join(map(re.escape, names))

            def expand(match):
                token = match[0]
                if token in names or token in ExpressionParser.FUNCTIONS:
                    return token
                if re.fullmatch(r"(?:" + alternatives + r"){2,}", token):
                    parts = re.findall(alternatives, token)
                    # When names share prefixes, require an unambiguous segmentation.
                    if "".join(parts) == token and all(
                        not other.startswith(name)
                        for name in names
                        for other in names
                        if other != name
                    ):
                        return "*".join(parts)
                return token

            source = re.sub(r"[A-Za-z][A-Za-z0-9_]*", expand, source)
        return source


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
    domain: tuple = ()
    trial_bracket_error: str = ""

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
    def select(
        self,
        result,
        parser,
        expr,
        requested,
        bracket_only,
        derivative_free,
        *,
        named_secant_trials=False,
    ):
        """Populate selection, required parameters and mathematical checks."""
        p = result.parameters
        n = len(result.variables)
        direct = ("hooke_jeeves", "univariate_search")
        bracket = ("fixed_bracketing", "variable_bracketing")
        bounded = bracket + ("golden_section", "interval_halving", "bisection", "secant")
        sign_ok = False
        ga = gb = None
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
            (method in ("bisection", "secant") or named_secant_trials)
            and all(k in p for k in ("lower", "upper"))
            and not sign_ok
        ):
            if named_secant_trials:
                message = (
                    "Secant starting guesses do not bracket the required stationary point. "
                    "Supply two trial points with a negative-to-positive derivative crossing for "
                    "minimization (positive-to-negative for maximization)."
                )
                if ga is not None and gb is not None:
                    message = (
                        f"Derivative at {p['lower']:g} = {sign * ga:g}; "
                        f"at {p['upper']:g} = {sign * gb:g}. " + message
                    )
                result.trial_bracket_error = message
                result.missing.append(message)
            else:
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
        if "max_iterations" in p and p["max_iterations"] > 100000:
            result.missing.append("Iteration limit must not exceed 100000.")
        if method in bracket and "max_iterations" in p and p["max_iterations"] < 3:
            result.missing.append("At least three bracket samples required.")
        if method in bracket and all(k in p for k in ("lower", "upper", "delta")):
            step_ratio = 1 if method == "fixed_bracketing" else p.get("ratio", (1 + 5**0.5) / 2)
            if p["delta"] * (1 + step_ratio) > p["upper"] - p["lower"]:
                result.missing.append("Grid must fit at least three samples within bounds.")
        if "ratio" in p and p["ratio"] <= 1:
            result.missing.append("Ratio greater than one.")
        if "initial" in p:
            v = p["initial"]
            count = len(v) if isinstance(v, tuple) else 1
            if count != n:
                result.missing.append("Initial coordinates matching variables.")
        if method not in bounded and ("lower" in p or result.domain):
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
    def analyze(self, question, *, method_override=None, _rank=True):
        """Return analysis without executing an optimization algorithm."""
        if not isinstance(question, str) or not question.strip():
            raise ValueError("Enter a mathematical question.")
        q = (
            QuestionParameters.normalize_notation(question.strip())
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
        eq = re.search(r"\b[A-Za-z]\s*\([^)]*\)\s*=(?!=)\s*", q, re.I)
        if not (start or eq):
            raise ValueError(
                "Use Minimize/Maximize followed by an expression or f(x) = expression."
            )
        tail = q[(eq or start).end() :]
        source = (
            re.split(
                r"\s+(?:over|on|between|in the interval|using|with|by|via|subject to|such that|where|domain|from|starting|initial|find|without|for|performing|after|tolerance|accuracy|precision|derivative tolerance|derivative accuracy|slope tolerance|gradient tolerance|recommend)\b|[,;\n]",
                tail,
                maxsplit=1,
                flags=re.I,
            )[0]
            .strip()
            .rstrip(".")
        )
        declared = QuestionParameters.declared_variables(q)
        source = QuestionParameters.normalize_expression(source, declared)
        parser = ExpressionParser()
        expr = parser.parse(source)
        variables = tuple(sorted(s.name for s in expr.free_symbols))
        if (
            declared
            and set(declared) != set(variables)
            and not (declared == ("x",) and len(variables) > 1)
        ):
            raise ValueError(
                "Objective variables do not match the declared function arguments."
            )
        if not variables:
            raise ValueError("Objective must contain a variable.")
        p = QuestionParameters.extract(q)
        methods = MethodIntent.requests(q, 2)
        r = AnalysisResult(source, goal, variables, None, p)
        if len(declared) > 1 and declared != variables and "initial" in p:
            r.warnings.append(
                "Initial coordinates matched to declared argument order; results use "
                + ", ".join(variables)
                + "."
            )
        if goal == "unknown":
            r.missing.append("Specify minimize or maximize.")
        if len(methods) > 1:
            r.missing.append("Choose one requested method.")
        if QuestionParameters.has_restrictions(q):
            try:
                if len(variables) != 1:
                    raise ValueError(
                        "General constraints are not supported by current solvers."
                    )
                r.domain = QuestionParameters.scalar_domain(q, variables[0])
                if not all(key in p for key in ("lower", "upper")):
                    raise ValueError(
                        "Provide a finite search interval or two starting guesses inside the stated domain."
                    )
                if not QuestionParameters.domain_contains_interval(
                    r.domain, p["lower"], p["upper"]
                ):
                    raise ValueError(
                        "The entire search interval must lie inside the stated domain (including both endpoints)."
                    )
                description = " and ".join(
                    f"{variables[0]} {op} {bound:g}" for op, bound in r.domain
                )
                r.warnings.append(
                    f"Stated domain: {description}. Search confined to the supplied interval."
                )
            except ValueError as exc:
                r.constraints.append(q)
                r.missing.append(str(exc))
                return r
        if method_override is not None and method_override not in ALIASES:
            raise ValueError("Unknown method override.")
        MethodSelector().select(
            r,
            parser,
            expr,
            method_override or (methods[0] if methods else None),
            MethodIntent.bracket_task(q),
            MethodIntent.derivative_free(q),
            named_secant_trials="secant" in methods
            and QuestionParameters.secant_guesses(q) is not None,
        )
        if MethodIntent.derivative_residual(q) and r.method not in (
            "bisection",
            "secant",
            "newton_raphson",
        ):
            r.missing.append(
                "The requested derivative residual is not this method's stopping test."
            )
        if QuestionParameters.relative_tolerance(q) and r.method not in (
            "golden_section",
            "interval_halving",
            "fixed_bracketing",
            "variable_bracketing",
        ):
            r.missing.append("Percentage accuracy requires relative interval-width stopping.")
        if (
            _rank
            and method_override is None
            and not methods
            and not r.constraints
            and r.goal != "unknown"
        ):
            from .recommendation import RecommendationEngine

            try:
                ranked = RecommendationEngine().ranked(question)
            except (ValueError, TypeError, NotImplementedError):
                ranked = ()
            if ranked:
                selected = self.analyze(question, method_override=ranked[0].method, _rank=False)
                selected.reason = "Automatic suitability: " + ranked[0].reason
                return selected
            if r.ready:
                r.missing.append(
                    "No automatically suitable method; check the domain, problem class and requested controls."
                )
        return r
