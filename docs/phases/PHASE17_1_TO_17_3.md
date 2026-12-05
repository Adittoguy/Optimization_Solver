# Batch 1 — Phases 17.1–17.3
Base: v1.1.0. Version unchanged until release. Install at project root.

- Shared explicit polynomial model, normalized inequalities/equalities, declared variables, linear classification.
- Graphical solver enumerates intersections; SciPy HiGHS independently checks linear feasibility, objective bounds and optimal-face multiplicity. No implicit nonnegative bounds.
- Nonlinear quadratic models: isolated stationary and boundary candidates only; no global certificate. Unknown is not infeasible. Curved unbounded regions are not certified. Plot shading is sampled, not a proof. Equality sets may be too thin to shade.
- Mathematical natural-language template only (objective followed by Subject to and separate constraint lines); arbitrary word problems are not parsed. Unit 5 simplex and full learning/exercise workspaces deferred.
- Chapter 4 Example 4.1 optimum (8,10), 38, not B. Example 4.2 exact (-1/2,1/6), -1/2, not rounded printed -0.6. Section 4.2.1 printed constraints admit (20,20); separate explicitly corrected conflicting example. Section 4.3 parallel constraint is x1+2x2<=14. Exercise 4.10 is bounded with maximum 150 at (0,50). Exercise 4.1 is continuous relaxation. Exercise 4.9 redundancy analysis deferred. Chapter 5 formulation provides future shared model; slack/surplus and simplex deferred.
- Existing numerical algorithms unchanged. Real Streamlit test skipped in this environment; local acceptance required. No new dependencies.
