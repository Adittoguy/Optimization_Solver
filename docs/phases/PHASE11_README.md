# Phase 11 — Mathematical Function Analyzer

Adds a standalone symbolic profile and an optional Analyze mathematical function button. Existing solver and method selection are unchanged. Analysis works even when solver parameters are missing, provided the existing question parser can extract the objective and goal.

```python
from optimization_solver.function_analyzer import FunctionAnalyzer
profile = FunctionAnalyzer().analyze('x**4-3*x**3+2', bounds=(1,3))
print(profile)
```

Scope is the supplied scalar interval or the full real coordinate space. Curvature is classified for the original objective; unimodality is goal-aware. Monotone objectives count as weakly unimodal. Stationary points are only listed when a finite set is resolved; an empty tuple does not certify absence. Multivariable curvature is supported for polynomial objectives with constant Hessians. Other unresolved properties are unknown. Domain refers to the simplified parsed expression; cancellation may hide exclusions. Nonsmooth derivative expressions are not treated as smooth. Symbolic computations have complexity guards but no hard execution timeout; public deployment requires resource isolation. No new dependencies. Existing natural-language limitations remain. Streamlit browser testing is pending.

Run `python -m unittest discover -s tests -v` and `python -m streamlit run app.py` from project root.

Phase 12 will consume this profile for method recommendations. No ranking or method comparison is implemented here.
