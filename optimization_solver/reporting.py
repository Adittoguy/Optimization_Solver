"""Non-mutating iteration reporting and export for OptimizationResult."""

from pathlib import Path
import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from .number_formatter import format_value, iteration_count
from .models import OptimizationResult

LABELS = {
    "iteration": "Iteration",
    "x": "x",
    "fx": "f(x)",
    "next_x": "Updated x",
    "next_fx": "f(updated x)",
    "trend": "Trend",
    "step": "Step",
    "lower": "Lower bound",
    "upper": "Upper bound",
    "x1": "x1",
    "x2": "x2",
    "f1": "f(x1)",
    "f2": "f(x2)",
    "mid": "Midpoint",
    "fm": "f(midpoint)",
    "next_lower": "Next lower",
    "next_upper": "Next upper",
    "relative_width": "Relative width",
    "first_derivative": "f′(x)",
    "second_derivative": "f″(x)",
    "g_lower": "f′(lower)",
    "g_upper": "f′(upper)",
    "derivative": "f′(x)",
    "alpha": "Alpha",
    "previous": "Previous point",
    "point": "Point",
    "pattern_point": "Pattern point",
}


class IterationReporter:
    """Render one solver result without altering its numerical history."""

    # ///////////////////////////////////////////////////////////////////////////////////////////////
    # // Function Name : __init__
    # // Description   : Store result and validate display precision.
    # // Input         : self, result: OptimizationResult, precision: int = 6
    # // Output        : See docstring and return value.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # ///////////////////////////////////////////////////////////////////////////////////////////////
    def __init__(self, result: OptimizationResult, precision: int = 6):
        """Store result and validate display precision."""
        if not isinstance(result, OptimizationResult):
            raise TypeError("Expected OptimizationResult")
        if type(precision) is not int or not 0 <= precision <= 15:
            raise ValueError("Precision must be an integer from 0 to 15")
        self.result = result
        self.precision = precision

    # ///////////////////////////////////////////////////////////////////////////////////////////////

    # // Function Name : table

    # // Description   : Return independent table with readable column labels and full precision.

    # // Input         : self

    # // Output        : See docstring and return value.

    # // Author        : Aditya Bhaskar Sanap

    # // Date          : 01/12/2026

    # ///////////////////////////////////////////////////////////////////////////////////////////////

    def table(self) -> pd.DataFrame:
        """Return independent table with readable column labels and full precision."""
        frame = pd.DataFrame(self.result.iterations)
        if frame.empty and not len(frame.columns):
            frame = pd.DataFrame(columns=["iteration"])
        return frame.rename(columns=LABELS)

    # ///////////////////////////////////////////////////////////////////////////////////////////////

    # // Function Name : summary

    # // Description   : Return termination metadata without claiming global optimality.

    # // Input         : self

    # // Output        : See docstring and return value.

    # // Author        : Aditya Bhaskar Sanap

    # // Date          : 01/12/2026

    # ///////////////////////////////////////////////////////////////////////////////////////////////

    def summary(self) -> pd.DataFrame:
        """Return termination metadata without claiming global optimality."""
        r = self.result
        label = "Sampled point" if "bracketing" in r.method else "Estimated point"
        return pd.DataFrame(
            [
                ("Method", r.method),
                (
                    label,
                    format_value(r.solution, self.precision) if r.solution is not None else "",
                ),
                ("Objective value", r.objective_value),
                ("Converged", r.converged),
                ("Iterations", iteration_count(r)),
                (
                    "Bracket",
                    format_value(r.bracket, self.precision) if r.bracket is not None else "",
                ),
                ("Message", r.message),
            ],
            columns=["Field", "Value"],
        )

    # ///////////////////////////////////////////////////////////////////////////////////////////////

    # // Function Name : render

    # // Description   : Format a terminal report using the selected display precision.

    # // Input         : self

    # // Output        : See docstring and return value.

    # // Author        : Aditya Bhaskar Sanap

    # // Date          : 01/12/2026

    # ///////////////////////////////////////////////////////////////////////////////////////////////

    def render(self) -> str:
        """Format a terminal report using the selected display precision."""
        return (
            self.summary()
            .apply(lambda c: c.map(lambda v: format_value(v, self.precision)))
            .to_string(index=False)
            + "\n\n"
            + self.table()
            .apply(lambda c: c.map(lambda v: format_value(v, self.precision)))
            .to_string(index=False)
        )

    # ///////////////////////////////////////////////////////////////////////////////////////////////

    # // Function Name : export_csv

    # // Description   : Write iteration records as UTF-8 CSV with full numeric precision.

    # // Input         : self, path

    # // Output        : See docstring and return value.

    # // Author        : Aditya Bhaskar Sanap

    # // Date          : 01/12/2026

    # ///////////////////////////////////////////////////////////////////////////////////////////////

    def export_csv(self, path) -> Path:
        """Write iteration records as UTF-8 CSV with full numeric precision."""
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        self.table().to_csv(target, index=False, encoding="utf-8-sig")
        return target

    # ///////////////////////////////////////////////////////////////////////////////////////////////

    # // Function Name : export_excel

    # // Description   : Write summary and iteration sheets with numeric cells and readable formatting.

    # // Input         : self, path

    # // Output        : See docstring and return value.

    # // Author        : Aditya Bhaskar Sanap

    # // Date          : 01/12/2026

    # ///////////////////////////////////////////////////////////////////////////////////////////////

    def export_excel(self, path) -> Path:
        """Write summary and iteration sheets with numeric cells and readable formatting."""
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        with pd.ExcelWriter(target, engine="openpyxl") as writer:
            self.summary().to_excel(writer, sheet_name="Summary", index=False)
            self.table().to_excel(writer, sheet_name="Iterations", index=False)
            for sheet in writer.book.worksheets:
                sheet.freeze_panes = "A2"
                sheet.auto_filter.ref = sheet.dimensions
                for cell in sheet[1]:
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.fill = PatternFill("solid", fgColor="243B53")
                for column in sheet.columns:
                    width = max(len(str(c.value or "")) for c in column)
                    sheet.column_dimensions[get_column_letter(column[0].column)].width = min(
                        65, max(12, width + 2)
                    )
                    for cell in column[1:]:
                        if isinstance(cell.value, float):
                            cell.number_format = (
                                (
                                    "0." + "#" * max(0, self.precision - 1) + "E+00"
                                    if self.precision > 1
                                    else "0E+00"
                                )
                                if cell.value
                                and (
                                    abs(cell.value) < 1e-4
                                    or abs(cell.value) >= 1e6
                                    or round(cell.value, self.precision) == 0
                                )
                                else (
                                    "0" + ("." + "#" * self.precision if self.precision else "")
                                )
                            )
                        if cell.data_type == "f":
                            cell.data_type = "s"
        return target
