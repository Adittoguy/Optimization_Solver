"""Execute selected eligible solvers and compare observed numerical outcomes."""

from dataclasses import dataclass
from time import perf_counter
from .number_formatter import format_value, iteration_count
from .engine import OptimizationEngine, EngineResult
from .recommendation import RecommendationEngine, MethodIntent
from .stopping import StoppingCriteria
import re
from .analyzer import OptimizationAnalyzer


@dataclass
class ComparisonRun:
    """One observed run, or its isolated failure."""

    method: str
    result: EngineResult | None
    elapsed_ms: float
    error: str = ""
    criterion: str = ""


class MethodComparison:
    """Compare existing solvers without changing their stopping criteria."""

    # // Function Name : compare
    # // Description   : Validate selection and time each solver independently.
    # // Input         : question, methods
    # // Output        : tuple of ComparisonRun
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def compare(self, question, methods, *, original_question=None):
        """Run eligible methods; never mix preliminary brackets with final solvers."""
        rows = {
            r.method: r
            for r in RecommendationEngine().recommend(
                question, original_question=original_question
            )
        }
        intent = original_question if original_question is not None else question
        explicit = MethodIntent.requested(intent, 2)
        local = bool(re.search(r"\blocal\s+(?:minimum|maximum|optimum)\b", intent, re.I))
        methods = tuple(dict.fromkeys(methods))
        if not methods:
            raise ValueError("Select at least one method.")
        for key in methods:
            row = rows.get(key)
            if (
                row is None
                or row.status == "Not applicable"
                or row.missing
                or (
                    row.reason.lower().startswith(("not unimodal", "unimodality fails"))
                    and not local
                    and key != explicit
                )
            ):
                raise ValueError("Method not ready: " + key)
        if len(methods) > 1 and any(rows[k].preliminary for k in methods):
            raise ValueError("Run preliminary bracketing separately.")
        output = []
        for key in methods:
            start = perf_counter()
            try:
                analysis = OptimizationAnalyzer().analyze(
                    question, method_override=key, _rank=False
                )
                criterion = StoppingCriteria.scalar(key, analysis.parameters)
                run = OptimizationEngine().solve(question, method_override=key)
                output.append(
                    ComparisonRun(
                        key, run, (perf_counter() - start) * 1000, criterion=criterion
                    )
                )
            except Exception as exc:
                output.append(
                    ComparisonRun(key, None, (perf_counter() - start) * 1000, str(exc))
                )
        return tuple(output)

    # // Function Name : table
    # // Description   : Summarize observed outcomes and relative objective gaps.
    # // Input         : runs
    # // Output        : list of dictionaries
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 02/12/2026
    def table(self, runs):
        """Report gap to best converged observed value, not true optimum error."""
        valid = [
            r.result
            for r in runs
            if r.result
            and r.method not in ("fixed_bracketing", "variable_bracketing")
            and r.result.result.converged
            and r.result.result.objective_value is not None
        ]
        best = None
        if valid:
            best = (min if valid[0].analysis.goal == "minimize" else max)(
                r.result.objective_value for r in valid
            )
        records = []
        for item in runs:
            r = item.result.result if item.result else None
            records.append(
                {
                    "Method": item.method,
                    "Point": format_value(r.solution) if r and r.solution is not None else "—",
                    "Objective Value": r.objective_value if r else None,
                    "Iterations": iteration_count(r) if r else None,
                    "Stopping criterion": item.criterion
                    or (
                        StoppingCriteria.scalar(item.method, item.result.analysis.parameters)
                        if item.result
                        else "Not executed"
                    ),
                    "Time (ms)": round(item.elapsed_ms, 3),
                    "Gap to best observed": (
                        abs(r.objective_value - best)
                        if r
                        and r.converged
                        and best is not None
                        and r.objective_value is not None
                        else None
                    ),
                    "Status": (
                        (
                            "Bracket found"
                            if r.bracket is not None
                            and item.method in ("fixed_bracketing", "variable_bracketing")
                            else (
                                "Requested count completed"
                                if r.message.startswith("Completed") and not r.converged
                                else "Converged" if r.converged else "Not converged"
                            )
                        )
                        if r
                        else "Error: " + item.error
                    ),
                }
            )
        return records
