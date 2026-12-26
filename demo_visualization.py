"""Generate plots for all nine algorithms."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from optimization_solver.visualization import OptimizationVisualizer
from demo_reporting import (
    FixedIntervalBracketing,
    VariableIntervalBracketing,
    GoldenSectionSearch,
    IntervalHalving,
    NewtonRaphson,
    Bisection,
    Secant,
    UnivariateSearch,
    HookeJeeves,
)


# ///////////////////////////////////////////////////////////////////////
# // Function Name : main
# // Description   : See function docstring.
# // Input         : See function signature.
# // Output        : See function docstring.
# // Author        : Aditya Bhaskar Sanap
# // Date          : 01/12/2026
# ///////////////////////////////////////////////////////////////////////
def main():
    """Run nine examples and save their applicable figures."""
    f = "2-4*x+exp(x)"
    g = "x**2+54/x"
    h = "(x-2)**2+(y+1)**2"
    cases = [
        (f, FixedIntervalBracketing().solve(expression=f, lower=0, upper=2.7, delta=0.5)),
        (f, VariableIntervalBracketing().solve(expression=f, lower=0, upper=5, delta=0.5)),
        (f, GoldenSectionSearch().solve(expression=f, lower=0.5, upper=2.61)),
        (f, IntervalHalving().solve(expression=f, lower=0.5, upper=2.61)),
        (g, NewtonRaphson().solve(expression=g, initial=1)),
        (g, Bisection().solve(expression=g, lower=2, upper=5)),
        (g, Secant().solve(expression=g, lower=2, upper=5)),
        (h, UnivariateSearch().solve(expression=h, initial=(0, 0))),
        (h, HookeJeeves().solve(expression=h, initial=(0, 0))),
    ]
    for expr, result in cases:
        v = OptimizationVisualizer(expr, result)
        bounds = (0, 5) if expr == f else (0.5, 6)
        figures = {"convergence": v.convergence()}
        if expr == h:
            figures.update(
                contour=v.landscape((-2, 4), (-3, 3)),
                surface=v.landscape((-2, 4), (-3, 3), surface=True),
            )
        else:
            figures["objective"] = v.objective(bounds)
            if any("lower" in r and "upper" in r for r in result.iterations):
                figures["intervals"] = v.intervals()
            if expr == g:
                figures["first_derivative"] = v.derivatives(bounds)
            if (
                isinstance(result.iterations[0], dict)
                and "second_derivative" in result.iterations[0]
            ):
                figures["second_derivative"] = v.derivatives(bounds, 2)
        for name, fig in figures.items():
            print(v.save(fig, f"output/graphs/{result.method}_{name}.png"))
            plt.close(fig)


if __name__ == "__main__":
    main()
