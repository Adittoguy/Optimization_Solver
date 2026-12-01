
import sympy as sp

from optimization_solver import ExpressionParser


# ///////////////////////////////////////////////////////////////////////////////////////////////////
# //
# //  Function Name   :   main
# //  Description     :   Demonstrates the mathematical expression parser.
# //  Input           :   No input parameters.
# //  Output          :   None.
# //  Author          :   Aditya Bhaskar Sanap
# //  Date            :   01/12/2026
# //
# ///////////////////////////////////////////////////////////////////////////////////////////////////

def main() -> None:
    """
    Demonstrate expression parsing, symbolic differentiation,
    and numerical evaluation.

    Returns:
        None.
    """

    parser = ExpressionParser()

    expression = parser.parse("x**2 + 54/x")

    x = next(iter(expression.free_symbols))

    first_derivative = parser.derivative(expression, x, order=1)

    second_derivative = parser.derivative(expression, x, order=2)

    print("Objective Function :", expression)
    print("First Derivative   :", first_derivative)
    print("Second Derivative  :", second_derivative)
    print("Function Value     :", parser.evaluate(expression, {"x": 3}))
    
    print("----------------------------------------------------------------------------------")
    
    from optimization_solver.methods.fixed_bracketing import (
    FixedIntervalBracketing
    )

    solver = FixedIntervalBracketing()

    result = solver.solve(
        expression="x**2 + 54/x",
        lower=1,
        upper=6,
        delta=0.5
    )

    print("Bracket:", result.bracket)
    print("Sampled minimum:", result.solution)
    print("Objective value:", result.objective_value)
    print("Converged:", result.converged)
    
    print("----------------------------------------------------------------------------------")
    
    
    from optimization_solver.analyzer import OptimizationAnalyzer

    analyzer = OptimizationAnalyzer()

    result = analyzer.analyze(
        "Minimize x**2 + 54/x over [2,5] with tolerance 0.01"
    )

    print("Expression:", result.expression)
    print("Goal:", result.goal)
    print("Variables:", result.variables)
    print("Selected Method:", result.method)
    print("Parameters:", result.parameters)
    print("Selection Reason:", result.reason)
    print("Missing Parameters:", result.missing)
    print("Ready:", result.ready)



if __name__ == "__main__":
    main()
