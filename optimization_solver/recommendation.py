"""Rule-based recommendations for the existing solver capabilities."""

from dataclasses import dataclass
import math
import re
from .expression_parser import ExpressionParser
from .analyzer import ALIASES, OptimizationAnalyzer
from .function_analyzer import FunctionAnalyzer


class MethodIntent:
    """Recognize explicit method instructions separately from model suggestions."""

    ALIASES = {
        2: ALIASES,
        3: {
            "Steepest Descent Method": r"steepest descent(?: method)?",
            "Conjugate Gradient Method": r"conjugate gradient(?: method)?",
        },
        4: {
            "Graphical optimization": r"graphical(?: optimization| method)?",
            "Simplex": r"simplex(?: method)?",
        },
        5: {
            "Graphical optimization": r"graphical(?: optimization| method)?",
            "Simplex": r"simplex(?: method)?",
        },
    }

    # // Function Name : requested
    # // Description   : Detect one explicitly requested method in the original question.
    # // Input         : cls, question, unit
    # // Output        : Method identifier or None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    @classmethod
    def requested(cls, question, unit):
        text = (question or "").replace("–", "-").replace("−", "-")
        hits = []
        for method, alias in cls.ALIASES.get(unit, {}).items():
            pattern = (
                r"(?<!without )(?<!not )\b(?:using|use|apply|by|via|with)\s+"
                r"(?:the\s+)?(?:" + alias + r")\b"
            )
            if re.search(pattern, text, re.I):
                hits.append(method)
        return hits[0] if len(hits) == 1 else None


@dataclass(frozen=True)
class MethodRecommendation:
    """Suitability evidence and execution prerequisites for one algorithm."""

    method: str
    name: str
    status: str
    reason: str
    missing: tuple
    preliminary: bool = False


class RecommendationEngine:
    """Evaluate all nine methods without executing any numerical solver."""

    RELIABILITY_ORDER = (
        "bisection",
        "golden_section",
        "interval_halving",
        "secant",
        "newton_raphson",
        "hooke_jeeves",
        "univariate_search",
        "fixed_bracketing",
        "variable_bracketing",
    )

    # // Function Name : recommend
    # // Description   : Evaluate method suitability against a parsed request.
    # // Input         : question
    # // Output        : tuple of MethodRecommendation
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def recommend(self, question, *, policy="reliability", original_question=None):
        """Return conservative recommendations; never discard explicit bounds."""
        import re

        r = OptimizationAnalyzer().analyze(question)
        # The legacy selector filters parameters for its chosen method. Recover
        # all recognized parameters using its own extraction rules, not a new NLP parser.
        from .analyzer import NUM

        p = dict(r.parameters)
        q = question.replace("−", "-").replace("–", "-")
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
                p[key] = float(m[1])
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
        if r.goal not in ("minimize", "maximize"):
            raise ValueError("Specify minimize or maximize.")
        bounded = "lower" in p and "upper" in p
        bounds = (p["lower"], p["upper"]) if bounded else None
        if r.constraints:
            raise ValueError("General constraints are not supported.")
        profile = FunctionAnalyzer().analyze(r.expression, r.goal, bounds)
        n = len(profile.variables)
        parser = ExpressionParser()
        f = parser.parse(r.expression)
        sign = 1 if r.goal == "minimize" else -1
        smooth = profile.differentiability == "twice differentiable"
        continuous = profile.continuity == "continuous"
        unimodal = profile.unimodality.startswith("unimodal")
        derivative_free = bool(
            re.search(
                r"derivative.free|without (?:using )?derivatives",
                q + " " + (original_question or ""),
                re.I,
            )
        )
        bracket_ok = False
        if bounded and n == 1 and smooth:
            try:
                d = parser.derivative(f, next(iter(f.free_symbols)))
                a, b = [sign * parser.evaluate(d, {profile.variables[0]: v}) for v in bounds]
                bracket_ok = a <= 0 <= b and a != b
            except (ValueError, TypeError):
                pass
        midpoint_evidence = ""
        if bracket_ok and not derivative_free and "tolerance" in p:
            try:
                midpoint = bounds[0] + (bounds[1] - bounds[0]) / 2
                point = {profile.variables[0]: midpoint}
                gradient = parser.evaluate(d, point)
                curvature = sign * parser.evaluate(
                    parser.derivative(f, next(iter(f.free_symbols)), 2), point
                )
                if (
                    p["tolerance"] > 0
                    and abs(gradient) <= p["tolerance"]
                    and curvature > 0
                    and a < 0 < b
                ):
                    midpoint_evidence = (
                        f"First midpoint x = {midpoint:.6g} satisfies the derivative "
                        "tolerance and curvature test."
                    )
            except (ValueError, TypeError, ArithmeticError):
                pass
        rows = []
        specs = [
            ("fixed_bracketing", "Fixed Interval Bracketing"),
            ("variable_bracketing", "Variable Interval Bracketing"),
            ("golden_section", "Golden Section Search"),
            ("interval_halving", "Interval Halving"),
            ("bisection", "Bisection"),
            ("secant", "Secant"),
            ("newton_raphson", "Newton–Raphson"),
            ("univariate_search", "Univariate Search"),
            ("hooke_jeeves", "Hooke–Jeeves"),
        ]
        for i, (key, name) in enumerate(specs):
            preliminary = i < 2
            required = (
                ("lower", "upper", "delta")
                if preliminary
                else (
                    ("lower", "upper", "tolerance")
                    if i < 6
                    else (
                        ("initial", "tolerance")
                        if i == 6
                        else ("initial", "alpha", "delta", "tolerance")
                    )
                )
            )
            missing = [k for k in required if k not in p]
            for k in ("tolerance", "alpha", "delta", "ratio", "max_iterations"):
                if (
                    k in p
                    and (k in required or k == "max_iterations" or (i == 1 and k == "ratio"))
                    and (
                        not math.isfinite(p[k])
                        or p[k] <= 0
                        or (k == "ratio" and p[k] <= 1)
                        or (k == "max_iterations" and (p[k] % 1 or (i == 0 and p[k] < 3)))
                    )
                ):
                    missing.append("valid " + k)
            status = "Conditional"
            reason = "Required mathematical conditions have not been established."
            if i < 7 and n != 1:
                status, reason = (
                    "Not applicable",
                    "This implementation requires exactly one variable.",
                )
            elif i >= 6 and bounded:
                status, reason = (
                    "Not applicable",
                    "This implementation does not enforce interval bounds.",
                )
            elif i in (4, 5, 6) and derivative_free:
                status, reason = (
                    "Not applicable",
                    "The question requires a derivative-free method.",
                )
            elif i < 6 and bounded and profile.continuity == "not continuous on scope":
                status, reason = (
                    "Not applicable",
                    "The search interval contains a domain or continuity break.",
                )
            elif preliminary:
                reason = "Locates a sampled interior valley; not a final optimizer. A suitable grid and interior valley are required."
                if bounded and continuous and not missing:
                    status = "Preliminary"
            elif i in (2, 3):
                if bounded and continuous and unimodal:
                    status, reason = (
                        "Applicable",
                        "Continuous and unimodal on the interval; derivative-free interval reduction.",
                    )
                elif profile.unimodality.startswith("not unimodal"):
                    reason = "Unimodality fails; global optimality cannot be assured."
            elif i in (4, 5):
                if bounded and smooth and bracket_ok and unimodal:
                    status, reason = (
                        "Applicable",
                        "Smooth unimodal objective with a valid derivative sign bracket for the requested goal.",
                    )
                elif bounded and smooth and not bracket_ok:
                    status, reason = (
                        "Not applicable",
                        "Required derivative sign bracket is absent.",
                    )
                else:
                    reason = "Requires continuous derivatives and a valid derivative sign bracket; may find only a local stationary point."
            elif i == 6:
                reason = "Fast local method; requires a suitable initial point and finite derivatives. No global convergence guarantee."
                if "initial" in p:
                    try:
                        x = p["initial"]
                        v = {profile.variables[0]: x}
                        parser.evaluate(f, v)
                        parser.evaluate(parser.derivative(f, next(iter(f.free_symbols))), v)
                        h = sign * parser.evaluate(
                            parser.derivative(f, next(iter(f.free_symbols)), 2), v
                        )
                        if h <= 0:
                            status, reason = (
                                "Not applicable",
                                "Initial curvature is not positive for the transformed objective.",
                            )
                        elif smooth:
                            status = "Applicable"
                    except (ValueError, TypeError):
                        status, reason = (
                            "Not applicable",
                            "Initial point or derivatives are invalid.",
                        )
            else:
                reason = "Derivative-free local coordinate exploration" + (
                    " with pattern acceleration." if i == 8 else "."
                )
                if "initial" in p:
                    try:
                        x = p["initial"]
                        x = x if isinstance(x, tuple) else (x,)
                        if len(x) != n:
                            raise ValueError("dimension")
                        parser.evaluate(f, dict(zip(profile.variables, x)))
                        status = "Applicable" if continuous else "Conditional"
                    except (ValueError, TypeError):
                        status, reason = (
                            "Not applicable",
                            "Initial point is invalid or has the wrong dimension.",
                        )
            if key == "bisection" and status == "Applicable" and midpoint_evidence:
                reason += " " + midpoint_evidence
            if missing and status in ("Applicable", "Preliminary"):
                status = "Conditional"
            rows.append(
                MethodRecommendation(key, name, status, reason, tuple(missing), preliminary)
            )
        # Prefer robust bracketed search, then derivative-free bounded search;
        # for unbounded local problems prefer Newton or pattern search.
        priorities = {
            "reliability": self.RELIABILITY_ORDER,
            "efficiency": (
                "newton_raphson",
                "secant",
                "golden_section",
                "interval_halving",
                "bisection",
                "hooke_jeeves",
                "univariate_search",
            ),
            "derivative-free": (
                "golden_section",
                "interval_halving",
                "hooke_jeeves",
                "univariate_search",
            ),
        }
        if policy not in priorities:
            raise ValueError("Unknown recommendation policy.")
        priority = priorities[policy]
        if policy == "efficiency" and bracket_ok and "tolerance" in p:
            try:
                midpoint = (bounds[0] + bounds[1]) / 2
                if abs(parser.evaluate(d, {profile.variables[0]: midpoint})) <= p["tolerance"]:
                    priority = ("bisection",) + tuple(k for k in priority if k != "bisection")
            except (ValueError, TypeError):
                pass
        for key in priority:
            for i, row in enumerate(rows):
                if row.method == key and row.status == "Applicable" and not row.preliminary:
                    rows[i] = MethodRecommendation(
                        row.method,
                        row.name,
                        "Recommended",
                        row.reason
                        + " Preferred by the "
                        + policy
                        + " policy; not a measured speed ranking.",
                        row.missing,
                        row.preliminary,
                    )
                    return tuple(rows)
        return tuple(rows)

    # // Function Name : ranked
    # // Description   : Return a deterministic top three of locally executable methods.
    # // Input         : question, original_question, limit
    # // Output        : Ordered MethodRecommendation records
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def ranked(self, question, *, original_question=None, limit=3):
        """Rank mathematical eligibility, not the order supplied by an LLM."""
        rows = self.recommend(question, original_question=original_question)
        requested = OptimizationAnalyzer().analyze(question)
        if original_question is not None and original_question != question:
            explicit = MethodIntent.requested(original_question, 2)
        else:
            explicit = (
                requested.method if requested.reason == "Explicit method request." else None
            )
        eligible = [
            row
            for row in rows
            if row.status in ("Recommended", "Applicable", "Preliminary", "Conditional")
            and not row.missing
            and (not row.preliminary or row.method == explicit)
            and OptimizationAnalyzer().analyze(question, method_override=row.method).ready
        ]
        status_order = {"Recommended": 0, "Applicable": 1, "Preliminary": 2, "Conditional": 3}
        eligible.sort(
            key=lambda row: (
                row.method != explicit,
                status_order[row.status],
                self.RELIABILITY_ORDER.index(row.method),
            )
        )
        return tuple(eligible[:limit])

    # // Function Name : compact_reason
    # // Description   : Shorten known recommendation messages for display.
    # // Input         : MethodRecommendation
    # // Output        : str
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def compact_reason(self, row):
        """Preserve the meaning of known messages; retain unfamiliar evidence."""
        reason = row.reason.split(" Preferred by the ")[0]
        labels = {
            "Required mathematical conditions have not been established.": "Conditions unverified",
            "This implementation requires exactly one variable.": "Single variable required",
            "This implementation does not enforce interval bounds.": "Bounds unsupported",
            "The question requires a derivative-free method.": "Derivatives not allowed",
            "The search interval contains a domain or continuity break.": "Domain or continuity break",
            "Locates a sampled interior valley; not a final optimizer. A suitable grid and interior valley are required.": "Initial bracket only",
            "Continuous and unimodal on the interval; derivative-free interval reduction.": "Continuous, unimodal",
            "Unimodality fails; global optimality cannot be assured.": "Not unimodal; local risk",
            "Smooth unimodal objective with a valid derivative sign bracket for the requested goal.": "Valid derivative bracket",
            "Required derivative sign bracket is absent.": "No derivative bracket",
            "Requires continuous derivatives and a valid derivative sign bracket; may find only a local stationary point.": "Derivative conditions unverified",
            "Fast local method; requires a suitable initial point and finite derivatives. No global convergence guarantee.": "Local search; suitable start needed",
            "Initial curvature is not positive for the transformed objective.": "Unsuitable initial curvature",
            "Initial point or derivatives are invalid.": "Invalid start or derivatives",
            "Derivative-free local coordinate exploration.": "Local coordinate search",
            "Derivative-free local coordinate exploration with pattern acceleration.": "Local pattern search",
            "Initial point is invalid or has the wrong dimension.": "Invalid initial point",
        }
        return labels.get(reason, reason)

    # // Function Name : render
    # // Description   : Present a compact table with optional full evidence.
    # // Input         : Streamlit module, recommendations
    # // Output        : None
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def render(self, st, rows):
        """Display all methods without changing the selected solver."""
        import pandas as pd

        st.subheader("Optimization method recommendations")
        order = ("Recommended", "Applicable", "Preliminary", "Conditional", "Not applicable")
        rows = sorted(rows, key=lambda r: order.index(r.status))
        records = []
        for row in rows:
            reason = self.compact_reason(row)
            if row.missing and row.status != "Not applicable":
                reason += "; needs " + ", ".join(row.missing)
            records.append({"Method": row.name, "Status": row.status, "Reason": reason})
        frame = pd.DataFrame(records, columns=["Method", "Status", "Reason"])
        colors = {
            "Recommended": "#16803c",
            "Applicable": "#16803c",
            "Preliminary": "#b7791f",
            "Conditional": "#b7791f",
            "Not applicable": "#888888",
        }
        styled = frame.style.map(
            lambda status: "color: " + colors.get(status, "#888888") + "; font-weight: 600",
            subset=["Status"],
        )
        st.dataframe(styled, hide_index=True, width="stretch", height=35 * (len(frame) + 1) + 3)
        st.caption("Policy-based recommendation; actual performance is measured separately.")
        with st.expander("Detailed reasoning"):
            for row in rows:
                st.markdown("**" + row.name + "** — " + row.reason)
                if row.missing:
                    st.caption("Required inputs: " + ", ".join(row.missing))
