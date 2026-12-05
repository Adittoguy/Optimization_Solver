# Phase 17.3.6A.2 — Targeted mathematical audit
Date: 05/12/2026

Academic references: supplied Chapter 1 and Chapter 2 PDFs only. SciPy is used solely as an independent numerical check.

## Confirmed implementation defect
Sections 2.2.2 and 2.2.3 require a strictly negative-to-positive derivative bracket for a unimodal minimization problem. The implementation additionally accepted stationary endpoints and could label a stationary maximum as converged. For f=x³−x² on [0,2], f'(0)=0 and f''(0)=−2. Both methods now require positive curvature before certifying a stationary minimum candidate, consistent with the sufficient condition used in Section 2.2.1. Zero curvature is inconclusive, not proof that no minimum exists. The derivative stopping tolerance and interval update formulas are unchanged. Positive curvature at an approximate stationary point is not a global optimality proof. Non-unimodal problems remain outside the standard guarantee.

## Verified numerical entries
All eleven Chapter 2 exercise entries execute and match independent targets within the explicit test tolerances. Exercise 2.3 brackets the analytic box optimum (30−sqrt(300))/6. Exercises 2.4–2.5 approximate that cut. Exercise 2.6 is compared with independent bounded numerical minimization on the implemented interval. Exercise 2.7 has theta=pi/3 and area=3sqrt(3). Exercise 2.8 uses the printed x³/16−27x/4, with minimum x=6 on [0,10]. Exercise 2.9 uses x/log(x), minimum e on the illustrative interval [2,5]; no global minimum over the entire positive domain excluding 1 is claimed. Exercises 2.10–2.12 have t=1.4, height=12.8. Chapter 1 box derivative and tour counts checked independently.

## Remaining findings and limitations
Section 2.3.1 explicitly reduces alpha after a full coordinate sweep; current shared engine repeats improving sweeps at unchanged alpha. User requested preservation of the existing schedule, so no change was made; exact fidelity remains unresolved. The current procedure must not be described as an exact implementation of that step schedule. Section 2.2.3 prose says half the interval is discarded; the secant intercept need not be the midpoint, so that claim is not generally true. Existing solver correctly uses the intercept. No changes to graphs or other methods in this patch. Full Chapter 1 content, all iteration rows, all graph geometry, and Chapters 3–4 have not been exhaustively validated. Two Streamlit integration tests skipped; local browser validation pending.

## Test execution
Baseline: 107 tests, 2 skipped. Patched: 110 tests, 2 skipped, no failures, 8.695 seconds.
