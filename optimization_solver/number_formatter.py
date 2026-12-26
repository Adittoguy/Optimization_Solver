"""Shared presentation formatting; never mutate numerical results."""

import math
from numbers import Integral, Real
from collections.abc import Mapping


# // Function Name : format_value
# // Description   : Format nested values for display.
# // Input         : See signature
# // Output        : See docstring
# // Author        : Aditya Bhaskar Sanap
# // Date          : 02/12/2026
def format_value(value, digits=6):
    """Return compact text, preserving nonzero small values in scientific notation."""
    if value is None:
        return "—"
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, Mapping):
        return "; ".join(f"{k}: {format_value(v, digits)}" for k, v in value.items())
    if isinstance(value, (tuple, list)):
        return "(" + ", ".join(format_value(v, digits) for v in value) + ")"
    if isinstance(value, Real):
        if isinstance(value, Integral) and abs(value) < 1000000:
            return str(value)
        v = float(value)
        if math.isnan(v):
            return "—"
        if math.isinf(v):
            return "∞" if v > 0 else "−∞"
        if v == 0:
            return "0"
        if abs(v) < 1e-4 or abs(v) >= 1e6 or round(v, digits) == 0:
            mantissa, exponent = f"{v:.{max(0,digits-1)}e}".split("e")
            return (
                mantissa.rstrip("0").rstrip(".") + "e" + str(int(exponent))
                if "." in mantissa
                else mantissa + "e" + str(int(exponent))
            )
        text = f"{v:.{digits}f}"
        return text.rstrip("0").rstrip(".") if "." in text else text
    return str(value)


# // Function Name : iteration_count
# // Description   : Count recorded outer iterations.
# // Input         : See signature
# // Output        : See docstring
# // Author        : Aditya Bhaskar Sanap
# // Date          : 02/12/2026
def iteration_count(result):
    """Count outer iterations; all current methods record one row per outer loop."""
    return len(result.iterations)
