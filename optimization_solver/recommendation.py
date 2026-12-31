"""Rule-based recommendations for the existing solver capabilities."""

from dataclasses import dataclass, replace
import math
import re
import sympy as sp
from sympy.calculus.util import continuous_domain
from .expression_parser import ExpressionParser
from .analyzer import ALIASES, BUDGET_METHODS, OptimizationAnalyzer, QuestionParameters
from .function_analyzer import FunctionAnalyzer


from .method_intent import MethodIntent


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
    def recommend(self, question, *, policy="adaptive", original_question=None):
        """Return conservative recommendations; never discard explicit bounds."""
        r = OptimizationAnalyzer().analyze(question, _rank=False)
        q = question.replace("−", "-").replace("–", "-")
        # Reuse the same extraction rules without the selector's method-specific filtering.
        p = QuestionParameters.extract(q)
        if r.goal not in ("minimize", "maximize"):
            raise ValueError("Specify minimize or maximize.")
        bounded = "lower" in p and "upper" in p
        bounds = (p["lower"], p["upper"]) if bounded else None
        if r.constraints:
            raise ValueError("; ".join(r.missing) or "General constraints are not supported.")
        if r.trial_bracket_error:
            # Named trial guesses are not arbitrary bounds for a different optimizer.
            raise ValueError(r.trial_bracket_error)
        profile = FunctionAnalyzer().analyze(r.expression, r.goal, bounds)
        n = len(profile.variables)
        parser = ExpressionParser()
        f = parser.parse(r.expression)
        sign = 1 if r.goal == "minimize" else -1
        smooth = profile.differentiability == "twice differentiable"
        continuous = profile.continuity == "continuous"
        unimodal = profile.unimodality.startswith("unimodal")
        # A normalized proposal supplies the mathematics, not authority to choose a method.
        intent = original_question if original_question is not None else question
        explicit = MethodIntent.requested(intent, 2)
        derivative_free = (
            MethodIntent.derivative_free(intent)
            or MethodIntent.derivative_free(q)
            or policy == "derivative-free"
        )
        bracket_task = MethodIntent.bracket_task(intent)
        stated_unimodal = bool(re.search(r"\bunimodal\b", intent, re.I))
        derivative_target = MethodIntent.derivative_target(intent)
        derivative_residual = MethodIntent.derivative_residual(intent)
        relative_tolerance = QuestionParameters.relative_tolerance(
            intent
        ) or QuestionParameters.relative_tolerance(q)
        bracket_ok = False
        if bounded and n == 1 and smooth:
            try:
                d = parser.derivative(f, next(iter(f.free_symbols)))
                a, b = [sign * parser.evaluate(d, {profile.variables[0]: v}) for v in bounds]
                bracket_ok = a <= 0 <= b and a != b
            except (ValueError, TypeError):
                pass
        midpoint_evidence = ""
        secant_evidence = ""
        endpoint_evidence = ""
        if bracket_ok and not derivative_free:
            # Verify the actual first candidates, not a predicted runtime or trial solve.
            try:
                first = parser.derivative(f, next(iter(f.free_symbols)))
                second = parser.derivative(first, next(iter(f.free_symbols)))
                threshold = p.get("tolerance", 0)
                endpoint = bounds[0] if a == 0 else bounds[1] if b == 0 else None
                candidates = {"midpoint": bounds[0] + (bounds[1] - bounds[0]) / 2}
                if a < 0 < b:
                    candidates["secant"] = bounds[0] - a * (bounds[1] - bounds[0]) / (b - a)
                if endpoint is not None:
                    candidates["endpoint"] = endpoint
                for kind, point in candidates.items():
                    coordinates = {profile.variables[0]: point}
                    gradient = parser.evaluate(first, coordinates)
                    curvature = sign * parser.evaluate(second, coordinates)
                    if threshold >= 0 and abs(gradient) <= threshold and curvature > 0:
                        # With fixed count, zero slope is the only early stationarity criterion.
                        wording = (
                            "satisfies the derivative tolerance and curvature test."
                            if "tolerance" in p
                            else "has zero derivative and suitable curvature."
                        )
                        if kind == "midpoint" and a < 0 < b:
                            midpoint_evidence = f"First midpoint x = {point:.6g} " + wording
                        elif kind == "secant":
                            secant_evidence = (
                                f"First secant estimate x = {point:.6g} " + wording
                            )
                        elif kind == "endpoint":
                            endpoint_evidence = (
                                f"Stationary endpoint x = {point:.6g} " + wording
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
            budget_only = (
                key in BUDGET_METHODS and "max_iterations" in p and "tolerance" not in p
            )
            if budget_only:
                required = tuple(k for k in required if k != "tolerance")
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
            elif relative_tolerance and i >= 4:
                status, reason = (
                    "Not applicable",
                    "Percentage accuracy specifies relative interval-width stopping.",
                )
            elif derivative_residual and i not in (4, 5, 6):
                status, reason = (
                    "Not applicable",
                    "The requested derivative residual is not this method's stopping test.",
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
                        (
                            "Continuous and unimodal on the interval; relative interval-width stopping without derivatives."
                            if key == "golden_section"
                            else "Continuous and unimodal on the interval; midpoint and quarter-point function comparisons."
                        ),
                    )
                elif profile.unimodality.startswith("not unimodal"):
                    reason = "Unimodality fails; global optimality cannot be assured."
            elif i in (4, 5):
                if bounded and smooth and bracket_ok and unimodal:
                    status, reason = (
                        "Applicable",
                        "Smooth unimodal objective with a valid derivative sign bracket for the requested goal.",
                    )
                elif (
                    bounded
                    and smooth
                    and bracket_ok
                    and profile.unimodality.startswith("not unimodal")
                ):
                    reason = "Not unimodal; derivative bracket can locate a local stationary candidate only."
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
                        elif smooth or self._smooth_near(f, x):
                            status = "Applicable"
                            reason = "Finite derivatives and suitable initial curvature; Newton uses the supplied local starting point."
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
                        status = "Applicable"
                        if not continuous:
                            reason += " Only finite sampled points are compared; continuity/global optimality is not established."
                    except (ValueError, TypeError):
                        status, reason = (
                            "Not applicable",
                            "Initial point is invalid or has the wrong dimension.",
                        )
            if key in ("bisection", "secant") and status == "Applicable":
                evidence = endpoint_evidence or (
                    midpoint_evidence if key == "bisection" else secant_evidence
                )
                if evidence:
                    reason += " " + evidence
            if budget_only and status == "Applicable":
                reason += (
                    f" Supports {p['max_iterations']} requested iterations without a tolerance."
                )
            if status != "Not applicable" and not missing:
                checked = OptimizationAnalyzer().analyze(
                    question, method_override=key, _rank=False
                )
                # Method override validates the exact numerical contract incl. dimensions/grid.
                if not checked.ready:
                    missing.extend(checked.missing)
            if missing and status in ("Applicable", "Preliminary"):
                status = "Conditional"
            rows.append(
                MethodRecommendation(key, name, status, reason, tuple(missing), preliminary)
            )
        # Ranking is calculated from the supplied controls and actual method evidence.
        # Legacy API policies remain available as explicitly selected alternatives.
        if policy == "adaptive":
            if bracket_task or explicit in ("fixed_bracketing", "variable_bracketing"):
                if "ratio" in p or re.search(
                    r"expanding|geometric|variable (?:search )?interval", intent, re.I
                ):
                    priority = ("variable_bracketing", "fixed_bracketing")
                else:
                    priority = ("fixed_bracketing", "variable_bracketing")
            elif bounded:
                if derivative_free:
                    priority = ("golden_section", "interval_halving")
                elif endpoint_evidence or midpoint_evidence:
                    priority = ("bisection", "golden_section", "interval_halving", "secant")
                elif QuestionParameters.secant_guesses(intent) is not None and bracket_ok:
                    priority = ("secant", "bisection", "golden_section", "interval_halving")
                elif derivative_target or (secant_evidence and not stated_unimodal):
                    priority = (
                        ("secant", "bisection", "golden_section", "interval_halving")
                        if secant_evidence
                        else ("bisection", "secant", "golden_section", "interval_halving")
                    )
                else:
                    priority = ("golden_section", "bisection", "interval_halving", "secant")
            elif n == 1:
                priority = ("newton_raphson", "univariate_search", "hooke_jeeves")
            else:
                priority = ("hooke_jeeves", "univariate_search")
        elif policy == "reliability":
            priority = self.RELIABILITY_ORDER
        elif policy == "efficiency":
            priority = (
                "newton_raphson",
                "secant",
                "golden_section",
                "interval_halving",
                "bisection",
                "hooke_jeeves",
                "univariate_search",
            )
            if midpoint_evidence or endpoint_evidence:
                priority = ("bisection",) + tuple(k for k in priority if k != "bisection")
        elif policy == "derivative-free":
            priority = (
                "golden_section",
                "interval_halving",
                "hooke_jeeves",
                "univariate_search",
            )
        else:
            raise ValueError("Unknown recommendation policy.")

        if explicit:
            priority = (explicit,) + tuple(k for k in priority if k != explicit)
        order = tuple(dict.fromkeys(priority + self.RELIABILITY_ORDER))
        rows.sort(key=lambda row: order.index(row.method))
        # Mark a recommendation only when prerequisites are established.
        for index, row in enumerate(rows):
            if row.missing or row.status not in ("Applicable", "Preliminary"):
                continue
            if row.preliminary != bool(
                bracket_task or explicit in ("fixed_bracketing", "variable_bracketing")
            ):
                continue
            reason = row.reason
            if row.method == explicit:
                reason += " Explicitly requested and validated."
            elif (
                row.method == "secant" and QuestionParameters.secant_guesses(intent) is not None
            ):
                reason += " The two supplied starting guesses form its derivative bracket."
            elif row.method == "golden_section" and policy == "adaptive":
                reason += " A bounded unimodal search fits interval reduction; no derivative data is required."
            elif row.method == "fixed_bracketing":
                reason += " A uniform increment fits the requested bracketing task."
            elif row.method == "variable_bracketing":
                reason += " Expanding increments fit the requested bracketing task."
            elif row.method == "hooke_jeeves":
                reason += (
                    " Pattern extrapolation is useful for multivariable coordinate exploration."
                )
            elif row.method == "univariate_search":
                reason += " A simple coordinate sweep fits the supplied search controls."
            rows[index] = replace(row, status="Recommended", reason=reason)
            break
        return tuple(rows)

    # // Function Name : _smooth_near
    # // Description   : Verify local derivative continuity at a scalar starting point.
    # // Author        : Aditya Bhaskar Sanap
    @staticmethod
    def _smooth_near(expression, start):
        symbol = next(iter(expression.free_symbols))
        d1 = sp.diff(expression, symbol)
        d2 = sp.diff(d1, symbol)
        if expression.has(sp.Abs) or any(
            d.has(sp.sign, sp.DiracDelta, sp.Piecewise, sp.Derivative) for d in (d1, d2)
        ):
            return False
        try:
            point = sp.Rational(str(start))
            return all(
                continuous_domain(d, symbol, sp.S.Reals).interior.contains(point) is sp.S.true
                for d in (expression, d1, d2)
            )
        except (NotImplementedError, ValueError, TypeError):
            return False

    # // Function Name : ranked
    # // Description   : Return a deterministic top three of locally executable methods.
    # // Input         : question, original_question, limit
    # // Output        : Ordered MethodRecommendation records
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 26/12/2026
    def ranked(self, question, *, original_question=None, limit=3):
        """Rank mathematical eligibility, not the order supplied by an LLM."""
        rows = self.recommend(question, original_question=original_question)
        intent = original_question if original_question is not None else question
        explicit = MethodIntent.requested(intent, 2)
        bracket_task = MethodIntent.bracket_task(intent) or explicit in (
            "fixed_bracketing",
            "variable_bracketing",
        )
        local_task = bool(re.search(r"\blocal\s+(?:minimum|maximum|optimum)\b", intent, re.I))
        eligible = [
            row
            for row in rows
            if row.status in ("Recommended", "Applicable", "Preliminary", "Conditional")
            and not row.missing
            and row.preliminary == bracket_task
            and (
                row.method == explicit
                or local_task
                or not row.reason.lower().startswith(("not unimodal", "unimodality fails"))
            )
        ]
        # Explicitly requested *eligible* method wins, then verified applicability,
        # then the problem-specific order calculated above. Conditional remains honest.
        status_order = {"Recommended": 0, "Applicable": 1, "Preliminary": 2, "Conditional": 3}
        eligible.sort(key=lambda row: (row.method != explicit, status_order[row.status]))
        return tuple(eligible[: max(0, min(limit, 3))])

    # // Function Name : pending
    # // Description   : Return suitable methods whose execution needs explicit missing controls.
    # // Author        : Aditya Bhaskar Sanap
    def pending(self, question, *, original_question=None, limit=3):
        intent = original_question if original_question is not None else question
        bracket_task = MethodIntent.bracket_task(intent) or MethodIntent.requested(
            intent, 2
        ) in ("fixed_bracketing", "variable_bracketing")
        controls = {"initial", "lower", "upper", "alpha", "delta", "tolerance"}
        return tuple(
            row
            for row in self.recommend(question, original_question=original_question)
            if row.status != "Not applicable"
            and row.missing
            and set(row.missing) <= controls
            and row.preliminary == bracket_task
            and not row.reason.lower().startswith(("not unimodal", "unimodality fails"))
        )[:limit]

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
    # // Description   : Present a single table with suitability evidence.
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
            reason = row.reason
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
        st.caption(
            "Suitability-based recommendation; actual performance is measured separately."
        )
