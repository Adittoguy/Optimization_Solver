# Unit 3 targeted accuracy audit — 05/12/2026
Sole academic source: supplied A. J. Kulkarni Chapter 3 PDF.

- Section 3.1 examples: corrected directional derivatives 8 and -11.2 already implemented; retain.
- Section 3.2 Example 3.1: independently expand phi = -13.5 -85 alpha +18.5 alpha²; alpha=85/37. Example 3.2 alpha=1/2. Existing tests verify both.
- Sections 3.3 and 3.4 Example 3.1: first three steepest descent updates (2,1/2), (5/2,3/2), (3,5/4), values -11/2,-27/4,-59/8. Fletcher–Reeves second beta=1/4; exact minimum (4,2), -8. Existing recurrence retained.
- Exercise 3.6: dot products -2 and -24. Exercises 3.7–3.10 existing tests cover early stopping and four-update cases.
- Gradient stopping does not establish optimality. Added explicit negative-curvature warning at returned point; dashboard uses warning rather than success in that case. The converged flag retains its gradient-tolerance meaning. No new search steps or methods.
- Existing analytical line search requires positive second derivative as in section 3.2; degenerate minima may be rejected. Polynomial degree and dimension limits remain. No claim of global convergence for nonconvex functions. Introductory alpha range conflicts with worked example; existing positive-ray interpretation retained and documented in unit3_content.py.
- Full suite: 115 tests, 113 passed, 2 skipped (Streamlit unavailable). Existing mock graph serialization tests passed; no live browser validation or exhaustive graph audit performed. Unit 4 and cross-unit validation pending.
