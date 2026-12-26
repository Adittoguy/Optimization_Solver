# Phase 17.3.6C — Cross-unit validation checkpoint
Date: 05/12/2026

Reconstructed Phase 17.3.5 plus all five subsequent audit patches. Sole academic references: supplied Chapters 1–4 by A. J. Kulkarni. Existing phase audit reports form the correction register; retain them together. Baseline 117 tests, 115 passed, 2 skipped.

## Corrections
- Chapter 4 Exercise 4.4: for t >= 0, (10+t,0) satisfies every constraint: first residual is -67-14t-t², second is -18t, and nonnegativity holds. Objective -10-t tends to negative infinity. The solver now checks feasible coordinate rays from calculated candidates using nonpositive coefficients of normalized inequality polynomials and identically zero equality polynomials. This is a sufficient certificate only; it does not claim to detect every nonlinear unbounded case. No finite optimum is reported for this minimization. The maximization remains a candidate (28,18), value 8.
- Linear equality geometry: clip against both signs of each equality and render zero-area intersections as segments/points instead of area shading. Floating-point clipping is subject to numerical precision; nonlinear equalities still use sampling.
- Ten Chapter 4 reference objective values, plotted candidate feasibility and hover values checked. All prior Unit 1–3 regression checks rerun. No search formulas in Units 1–3 modified.

## Validation
120 tests executed, 118 passed, 2 skipped, 13.011 seconds. Skipped: real Streamlit workspace and session-state integration tests (Streamlit not installed). Plotly data and serialization checked, not live browser interaction.

## Open issues / release gates
- Chapter 1 aquarium height 10 vs 100: author clarification required. Approximate Pareto figure data and closed cylinder assumption remain disclosed.
- Chapter 2 direct search sweep schedule differs from literal source wording; retained per user direction, not certified as exact fidelity.
- Chapter 3 step-size range conflicts with worked example; existing positive step interpretation retained. Degenerate stationary points not globally certified.
- Chapter 4 general nonlinear global optimality and recession certification, nonlinear equality geometry, and exhaustive exercise coverage remain open.
- Full independent verification of every iteration row and every graph across all units is not complete. Local browser and regression acceptance pending. This checkpoint is not a certified stable release.
