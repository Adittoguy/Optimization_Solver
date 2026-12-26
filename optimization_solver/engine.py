"""Integrate question analysis, numerical solvers, reporting and plotting."""

from dataclasses import dataclass
from pathlib import Path
from copy import deepcopy
from .analyzer import OptimizationAnalyzer, AnalysisResult
from .models import OptimizationResult
from .reporting import IterationReporter
from .visualization import OptimizationVisualizer
from .methods.fixed_bracketing import FixedIntervalBracketing
from .methods.variable_bracketing import VariableIntervalBracketing
from .methods.golden_section import GoldenSectionSearch
from .methods.interval_halving import IntervalHalving
from .methods.newton_raphson import NewtonRaphson
from .methods.bisection import Bisection
from .methods.secant import Secant
from .methods.univariate_search import UnivariateSearch
from .methods.hooke_jeeves import HookeJeeves

REGISTRY = dict(
    fixed_bracketing=FixedIntervalBracketing,
    variable_bracketing=VariableIntervalBracketing,
    golden_section=GoldenSectionSearch,
    interval_halving=IntervalHalving,
    newton_raphson=NewtonRaphson,
    bisection=Bisection,
    secant=Secant,
    univariate_search=UnivariateSearch,
    hooke_jeeves=HookeJeeves,
)


@dataclass
class EngineResult:
    """Keep original analysis and restored result alongside internal minimization history."""

    analysis: AnalysisResult
    result: OptimizationResult
    internal_result: OptimizationResult


class OptimizationEngine:
    """Dispatch validated questions and export their numerical results."""

    # //////////////////////////////////////////////////////////////
    # // Function Name : solve
    # // Description   : See docstring.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def solve(self, question: str, *, method_override=None) -> EngineResult:
        """Analyze and execute a question, preserving original objective signs."""
        a = OptimizationAnalyzer().analyze(question, method_override=method_override)
        if not a.ready or a.constraints:
            raise ValueError(
                "Request not ready: " + "; ".join(a.missing or ["Unsupported constraints"])
            )
        p = dict(a.parameters)
        if a.method == "newton_raphson" and isinstance(p.get("initial"), tuple):
            p["initial"] = p["initial"][0]
        expr = "-(" + a.expression + ")" if a.goal == "maximize" else a.expression
        internal = REGISTRY[a.method]().solve(expression=expr, **p)
        result = deepcopy(internal)
        if a.goal == "maximize":
            if result.objective_value is not None:
                result.objective_value = -result.objective_value
            for row in result.iterations:
                for key in (
                    "fx",
                    "next_fx",
                    "f1",
                    "f2",
                    "fm",
                    "f_mid",
                    "first_derivative",
                    "second_derivative",
                    "g_lower",
                    "g_upper",
                    "derivative",
                ):
                    if key in row and row[key] is not None:
                        row[key] = -row[key]
                if row.get("trend") in ("increasing", "decreasing"):
                    row["trend"] = {"increasing": "decreasing", "decreasing": "increasing"}[
                        row["trend"]
                    ]
            result.message += " (Maximization via negated objective.)"
        return EngineResult(a, result, internal)

    # //////////////////////////////////////////////////////////////
    # // Function Name : export
    # // Description   : See docstring.
    # // Input         : See signature.
    # // Output        : See docstring.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/12/2026
    # //////////////////////////////////////////////////////////////
    def export(self, run: EngineResult, directory, *, graphs=True, precision=6):
        """Export reports and available figures into a new directory; return paths and plot warnings."""
        import matplotlib.pyplot as plt

        folder = Path(directory)
        folder.mkdir(parents=True, exist_ok=False)
        reporter = IterationReporter(run.result, precision=precision)
        paths = [folder / "iterations.csv", folder / "report.xlsx"]
        reporter.export_csv(paths[0])
        reporter.export_excel(paths[1])
        (folder / "question_summary.txt").write_text(
            f"Objective: {run.analysis.expression}\nGoal: {run.analysis.goal}\n"
            + reporter.render()
            + "\nWarnings: "
            + "; ".join(run.analysis.warnings),
            encoding="utf-8",
        )
        paths.append(folder / "question_summary.txt")
        warnings = []
        if not graphs:
            return paths, warnings
        a, r = run.analysis, run.result
        v = OptimizationVisualizer(a.expression, r)
        jobs = {}
        if r.iterations:
            # For maximization use internal history so min(sample) means best original sample.
            if a.goal == "maximize":
                iv = OptimizationVisualizer("-(" + a.expression + ")", run.internal_result)
                jobs["convergence_negated_objective"] = iv.convergence
            else:
                jobs["convergence"] = v.convergence
        if any("lower" in row and "upper" in row for row in r.iterations):
            jobs["intervals"] = v.intervals
        if len(a.variables) == 1:
            if "lower" in a.parameters:
                bounds = (a.parameters["lower"], a.parameters["upper"])
            else:
                points = [
                    row[key] for row in r.iterations for key in ("x", "next_x") if key in row
                ]
                if r.solution:
                    points.append(r.solution[0])
                initial = a.parameters.get("initial", 0)
                points.append(initial[0] if isinstance(initial, tuple) else initial)
                lo, hi = min(points), max(points)
                pad = max((hi - lo) * 0.1, 0.1)
                bounds = (lo - pad, hi + pad)
            jobs["objective"] = lambda: v.objective(bounds)
            if a.method in ("newton_raphson", "bisection", "secant"):
                jobs["first_derivative"] = lambda: v.derivatives(bounds)
            if a.method == "newton_raphson":
                jobs["second_derivative"] = lambda: v.derivatives(bounds, 2)
        elif len(a.variables) == 2:
            points = [a.parameters["initial"]]
            points.extend(row["point"] for row in r.iterations if "point" in row)
            if r.solution:
                points.append(r.solution)
            bounds = [
                (min(p[i] for p in points) - 1, max(p[i] for p in points) + 1) for i in range(2)
            ]
            jobs["contour"] = lambda: v.landscape(*bounds)
            jobs["surface"] = lambda: v.landscape(*bounds, surface=True)
        else:
            warnings.append("Landscape unavailable for more than two variables.")
        for name, job in jobs.items():
            before = set(plt.get_fignums())
            try:
                fig = job()
                path = folder / (name + ".png")
                v.save(fig, path)
                paths.append(path)
            except (ValueError, ArithmeticError) as exc:
                warnings.append(f"{name}: {exc}")
            finally:
                for number in set(plt.get_fignums()) - before:
                    plt.close(number)
        return paths, warnings
