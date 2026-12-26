"""Demonstrate structured analysis without running solvers."""

from dataclasses import asdict
from pprint import pprint
from optimization_solver.analyzer import OptimizationAnalyzer

if __name__ == "__main__":
    analyzer = OptimizationAnalyzer()
    while True:
        question = input("Optimization question (blank to exit): ").strip()
        if not question:
            break
        try:
            result = analyzer.analyze(question)
            pprint(asdict(result))
            print("Ready:", result.ready)
        except ValueError as exc:
            print("Invalid question:", exc)
