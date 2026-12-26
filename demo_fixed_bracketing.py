"""Run the textbook fixed interval bracketing example."""

from optimization_solver.methods.fixed_bracketing import FixedIntervalBracketing


# /////////////////////////////////////////////////////////////////////////////////////////////////
# // Function Name   : main
# // Description     : Display the textbook example and iteration history.
# // Input           : None.
# // Output          : None; prints results.
# // Author          : Aditya Bhaskar Sanap
# // Date            : 01/12/2026
# /////////////////////////////////////////////////////////////////////////////////////////////////
def main():
    """Execute and display the fixed-grid example."""
    result = FixedIntervalBracketing().solve(
        expression="2-4*x+exp(x)", lower=0, upper=2.7, delta=0.5
    )
    print(f"{'Iteration':>9} {'x':>10} {'f(x)':>12}  Trend")
    for row in result.iterations:
        print(f"{row['iteration']:9d} {row['x']:10.4f} {row['fx']:12.6f}  {row['trend']}")
    print("Bracket:", result.bracket)
    print("Sampled minimum:", result.solution)
    print("Converged:", result.converged)
    print(result.message)


if __name__ == "__main__":
    main()
