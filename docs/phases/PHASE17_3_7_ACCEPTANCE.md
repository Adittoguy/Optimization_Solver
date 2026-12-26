# Phase 17.3.7 — Release acceptance checkpoint
05/12/2026

Reconstructed the full Phase 17.3.5 archive and applied all subsequent accuracy patches through 17.3.6C in order. Baseline: 120 tests, 118 passed, 2 skipped. Added two independent reference regression tests; no production code changed.

## Exact mathematical checks
Sole academic reference for these checks: supplied Chapter 4, page 89, Exercises 4.3 and 4.4.
- Exercise 4.3: x1<=3 implies (x1-4)^2>=1; equality at feasible (3,2) proves minimum 1. Convex objective on the bounded polygon attains a maximum at a vertex; vertices (0,0), (3,0), (3,7/2), (0,5) yield 20, 5, 13/4, 25. Maximum 25 at (0,5). Both solver directions checked.
- Exercise 4.4: second constraint implies x1>=10+x2^2/18, hence objective <=8-(x2-18)^2/18<=8. Feasible (28,18) attains 8. Previous ray proof establishes unbounded minimization. Solver maximum candidate agrees with the independent proof; general nonlinear solver certification unchanged.

## Test result
122 tests run, 120 passed, 2 skipped, 15.101 seconds. Streamlit unavailable; real widget integration tests skipped. Local acceptance and browser inspection still required.

## Open gates
See PHASE17_3_6C_VALIDATION.md and preceding audit reports for the correction register. Aquarium bound requires author clarification; direct search sweep schedule and Unit 3 step-size range remain documented discrepancies. General nonlinear optimality, nonlinear equality geometry, exhaustive iteration/graph coverage and live browser validation remain open. No claim of exhaustive certification or stable public release. No external academic references or new solving procedures introduced.
