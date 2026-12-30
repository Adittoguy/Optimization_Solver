"""Recognize explicit instructions independently of AI method suggestions."""

import re

ALIASES = {
    "fixed_bracketing": r"fixed(?: search)? interval(?: bracketing)?|fixed bracketing",
    "variable_bracketing": r"variable(?: search)? interval(?: bracketing)?|variable bracketing",
    "golden_section": r"golden[ -]section(?: search)?",
    "interval_halving": r"interval[ -]halving",
    "newton_raphson": r"newton[ -]raphson",
    "bisection": r"bisection",
    "secant": r"secant",
    "univariate_search": r"uni[ -]?variate(?: search)?",
    "hooke_jeeves": r"hooke?[ -]jeeves(?: pattern search)?",
}


class MethodIntent:
    """Separate requested methods, search goals and prohibited derivatives."""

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

    # // Function Name : normalize
    # // Description   : Normalize punctuation without modifying mathematical intent.
    # // Author        : Aditya Bhaskar Sanap
    @staticmethod
    def normalize(question):
        return (question or "").replace("–", "-").replace("−", "-").replace("—", "-")

    # // Function Name : requests
    # // Description   : Match affirmative instructions, not casual method mentions.
    # // Author        : Aditya Bhaskar Sanap
    @classmethod
    def requests(cls, question, unit):
        text = cls.normalize(question)
        hits = []
        for method, alias in cls.ALIASES.get(unit, {}).items():
            pattern = (
                r"(?<!without )(?<!not )\b(?:using|use|apply|by|via|with)\s+"
                r"(?:the\s+)?(?:" + alias + r")(?:\s+method)?\b"
            )
            if re.search(pattern, text, re.I):
                hits.append(method)
        return tuple(hits)

    # // Function Name : requested
    # // Description   : Return exactly one explicitly requested algorithm.
    # // Author        : Aditya Bhaskar Sanap
    @classmethod
    def requested(cls, question, unit):
        hits = cls.requests(question, unit)
        return hits[0] if len(hits) == 1 else None

    # // Function Name : derivative_free
    # // Description   : Recognize explicit prohibition of derivative calculations.
    # // Author        : Aditya Bhaskar Sanap
    @classmethod
    def derivative_free(cls, question):
        return bool(
            re.search(
                r"\bderivative[ -]free\b|\bwithout\s+(?:(?:using|calculating|evaluating)\s+)?"
                r"(?:any\s+)?derivatives?\b|\b(?:do not|don't)\s+(?:use|calculate|evaluate)\s+derivatives?\b",
                cls.normalize(question),
                re.I,
            )
        )

    # // Function Name : bracket_task
    # // Description   : Distinguish finding an initial bracket from solving inside one.
    # // Author        : Aditya Bhaskar Sanap
    @classmethod
    def bracket_task(cls, question):
        return bool(
            re.search(
                r"\b(?:find|determine|locate|establish|obtain|identify)\s+(?:(?:an?|the|initial|"
                r"promising|suitable|minimum|maximum|search)\s+){0,5}(?:bracket(?:ed interval)?|promising interval)\b"
                r"|\bbracket\s+(?:the|a)\s+(?:minimum|maximum|optimum)\b",
                cls.normalize(question),
                re.I,
            )
        )

    # // Function Name : derivative_residual
    # // Description   : Recognize a specifically requested derivative stopping criterion.
    # // Author        : Aditya Bhaskar Sanap
    @classmethod
    def derivative_residual(cls, question):
        return bool(
            re.search(
                r"\b(?:derivative|gradient|slope)\s+(?:tolerance|accuracy|residual)\b",
                cls.normalize(question),
                re.I,
            )
        )

    # // Function Name : derivative_target
    # // Description   : Identify requests specifically about slope/stationarity accuracy.
    # // Author        : Aditya Bhaskar Sanap
    @classmethod
    def derivative_target(cls, question):
        return not cls.derivative_free(question) and bool(
            re.search(
                r"\b(?:derivative|gradient|slope)\s+(?:tolerance|accuracy|residual)\b"
                r"|\b(?:using|use)\s+(?:the\s+)?(?:first\s+)?derivatives?\b"
                r"|\b(?:find|locate|approximate)\s+(?:a|the)\s+stationary point\b",
                cls.normalize(question),
                re.I,
            )
        )

    # // Function Name : strip_instruction
    # // Description   : Remove one affirmative method clause from mathematical text.
    # // Author        : Aditya Bhaskar Sanap
    @classmethod
    def strip_instruction(cls, question, unit):
        text = cls.normalize(question)
        hits = cls.requests(text, unit)
        if len(hits) > 1:
            raise ValueError("Choose one explicitly requested method.")
        if not hits:
            return text.strip(), None
        alias = cls.ALIASES[unit][hits[0]]
        phrase = (
            r"(?:using|use|apply|by|via|with)\s+(?:the\s+)?(?:" + alias + r")(?:\s+method)?"
        )
        # Accept a method instruction before the objective, before Subject to, or at the end.
        text = re.sub(
            r"^\s*(?:solve\s+)?" + phrase + r"\s*[:,.]?\s*(?=minimi[sz]e|maximi[sz]e)",
            "",
            text,
            flags=re.I,
        )
        text = re.sub(r"\s+" + phrase + r"\s*(?=subject to|s\.t\.)", " ", text, flags=re.I)
        text = re.sub(r"[\s,;.]+(?:solve\s+)?" + phrase + r"\s*\.?\s*$", "", text, flags=re.I)
        return text.strip(), hits[0]
