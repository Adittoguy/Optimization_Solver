from optimization_solver.methods.variable_bracketing import VariableIntervalBracketing
from optimization_solver.methods.golden_section import GoldenSectionSearch
from optimization_solver.methods.interval_halving import IntervalHalving
from optimization_solver.methods.newton_raphson import NewtonRaphson
from optimization_solver.methods.bisection import Bisection
from optimization_solver.methods.secant import Secant
from optimization_solver.methods.univariate_search import UnivariateSearch
from optimization_solver.methods.hooke_jeeves import HookeJeeves


# /////////////////////////////////////////////////////////////////////////////////////////////////
# //
# //  Function Name   :   main
# //  Description     :   Demonstrate all eight remaining methods and print their results.
# //  Input           :   None
# //  Output          :   See function docstring and return value.
# //  Author          :   Aditya Bhaskar Sanap
# //  Date            :   01/12/2026
# //
# /////////////////////////////////////////////////////////////////////////////////////////////////
def main():
    """Demonstrate all eight remaining methods and print their results."""
    r = VariableIntervalBracketing().solve(
        expression="2-4*x+exp(x)", lower=0, upper=5, delta=0.5
    )
    print(
        r.method,
        r.solution,
        r.objective_value,
        r.converged,
        "iterations:",
        len(r.iterations),
        "bracket:",
        r.bracket,
    )
    r = GoldenSectionSearch().solve(expression="2-4*x+exp(x)", lower=0.5, upper=2.61)
    print(
        r.method,
        r.solution,
        r.objective_value,
        r.converged,
        "iterations:",
        len(r.iterations),
        "bracket:",
        r.bracket,
    )
    r = IntervalHalving().solve(expression="2-4*x+exp(x)", lower=0.5, upper=2.61)
    print(
        r.method,
        r.solution,
        r.objective_value,
        r.converged,
        "iterations:",
        len(r.iterations),
        "bracket:",
        r.bracket,
    )
    r = NewtonRaphson().solve(expression="x**2+54/x", initial=1)
    print(
        r.method,
        r.solution,
        r.objective_value,
        r.converged,
        "iterations:",
        len(r.iterations),
        "bracket:",
        r.bracket,
    )
    r = Bisection().solve(expression="x**2+54/x", lower=2, upper=5)
    print(
        r.method,
        r.solution,
        r.objective_value,
        r.converged,
        "iterations:",
        len(r.iterations),
        "bracket:",
        r.bracket,
    )
    r = Secant().solve(expression="x**2+54/x", lower=2, upper=5)
    print(
        r.method,
        r.solution,
        r.objective_value,
        r.converged,
        "iterations:",
        len(r.iterations),
        "bracket:",
        r.bracket,
    )
    r = UnivariateSearch().solve(expression="(x-2)**2+(y+1)**2", initial=(0, 0))
    print(
        r.method,
        r.solution,
        r.objective_value,
        r.converged,
        "iterations:",
        len(r.iterations),
        "bracket:",
        r.bracket,
    )
    r = HookeJeeves().solve(expression="(x-2)**2+(y+1)**2", initial=(0, 0))
    print(
        r.method,
        r.solution,
        r.objective_value,
        r.converged,
        "iterations:",
        len(r.iterations),
        "bracket:",
        r.bracket,
    )


if __name__ == "__main__":
    main()
