"""Interactive offline optimization CLI."""

import matplotlib

matplotlib.use("Agg")
from datetime import datetime
from optimization_solver.engine import OptimizationEngine
from optimization_solver.reporting import IterationReporter


# //////////////////////////////////////////////////////////////
# // Function Name : main
# // Description   : See docstring.
# // Input         : See signature.
# // Output        : See docstring.
# // Author        : Aditya Bhaskar Sanap
# // Date          : 01/12/2026
# //////////////////////////////////////////////////////////////
def main():
    """Read questions until blank input; solve and export each valid request."""
    engine = OptimizationEngine()
    while True:
        try:
            question = input("Optimization question (blank to exit): ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not question:
            break
        try:
            run = engine.solve(question)
            print("Goal:", run.analysis.goal, "| Method:", run.analysis.method)
            print(IterationReporter(run.result).render())
            for warning in run.analysis.warnings:
                print("Warning:", warning)
            paths, warnings = engine.export(
                run, "output/run_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            )
            for path in paths:
                print(path)
            for warning in warnings:
                print("Plot warning:", warning)
        except (ValueError, ArithmeticError, OSError) as exc:
            print("Error:", exc)


if __name__ == "__main__":
    main()
