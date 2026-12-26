# Unit 1 targeted accuracy audit — 05/12/2026

Academic reference: supplied Unit 1 Introduction to Optimization PDF only.

- Exercise 1.5, pp. 18–19: radius <= 2.5, height <= 20 implies volume <= 125 pi < 500. Preserve infeasibility; add missing surface-area objective graph and explicit constraints. Closed cylinder is an explicit assumption; zero dimensions in plots are limiting values, not physical designs.
- Section 1.3: display both chord inequalities; use analytic minimum distance of a chord between unit-circle points, sqrt((1+dot(a,b))/2), instead of sampled minimum for ring membership (display tolerance 1e-9).
- Section 1.4.2: clarify Pareto optimality using absence of a feasible dominating alternative; approximate Fig. 1.14 points remain labeled approximate, not simulation results.
- Section 1.1: equality residual must be zero; existing correct mathematical behavior retained, redundant wording removed.
- Section 1.4.5 equations 1.31–1.33: at b=32,h=8,A=8, cost 388.8, residuals 0 and -17. Existing formulas unchanged.
- Table 1.3: 49!/2 approximately 3.04140932e62, consistent with printed count. Exercise 1.15 directed count uses (n-1)!.
- Problem 1.3: existing production constraints match equations 1.12–1.14; existing tests check continuous optimum (1500/3.5,0). Exercise 1.14 continuous optimum (80,120) verified by existing tests.
- Existing aquarium 10 vs 100 height discrepancy remains explicitly disclosed; intended bound cannot be resolved without author clarification. No change.

Validation: python -m unittest discover -s tests -v: 112 run, 110 passed, 2 skipped, 8.012 s. Mock rendering, not live browser testing. Targeted audit, not exhaustive certification of every source figure or exercise. No Unit 2–4 numerical engine changes. Apply after Phase 17.3.6A.2.
