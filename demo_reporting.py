"""Generate reports for all nine algorithms."""

from optimization_solver.reporting import IterationReporter
from optimization_solver.methods.fixed_bracketing import FixedIntervalBracketing
from optimization_solver.methods.variable_bracketing import VariableIntervalBracketing
from optimization_solver.methods.golden_section import GoldenSectionSearch
from optimization_solver.methods.interval_halving import IntervalHalving
from optimization_solver.methods.newton_raphson import NewtonRaphson
from optimization_solver.methods.bisection import Bisection
from optimization_solver.methods.secant import Secant
from optimization_solver.methods.univariate_search import UnivariateSearch
from optimization_solver.methods.hooke_jeeves import HookeJeeves

# ///////////////////////////////////////////////////////////////////////////////////////////////

# // Function Name : main

# // Description   : Run textbook examples and export their histories.

# // Input         :

# // Output        : See docstring and return value.

# // Author        : Aditya Bhaskar Sanap

# // Date          : 01/12/2026

# ///////////////////////////////////////////////////////////////////////////////////////////////


def main():
    """Run textbook examples and export their histories."""
    f = "2-4*x+exp(x)"
    g = "x**2+54/x"
    h = "(x-2)**2+(y+1)**2"
    results = [
        FixedIntervalBracketing().solve(expression=f, lower=0, upper=2.7, delta=0.5),
        VariableIntervalBracketing().solve(expression=f, lower=0, upper=5, delta=0.5),
        GoldenSectionSearch().solve(expression=f, lower=0.5, upper=2.61),
        IntervalHalving().solve(expression=f, lower=0.5, upper=2.61),
        NewtonRaphson().solve(expression=g, initial=1),
        Bisection().solve(expression=g, lower=2, upper=5),
        Secant().solve(expression=g, lower=2, upper=5),
        UnivariateSearch().solve(expression=h, initial=(0, 0)),
        HookeJeeves().solve(expression=h, initial=(0, 0)),
    ]
    for result in results:
        reporter = IterationReporter(result)
        print(reporter.render(), end="\n\n")
        reporter.export_csv("output/" + result.method + ".csv")
        reporter.export_excel("output/" + result.method + ".xlsx")


if __name__ == "__main__":
    main()
