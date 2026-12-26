# Unit 4 targeted accuracy audit — 05/12/2026

Sole academic reference: supplied Chapter 4, Graphical Optimization, A. J. Kulkarni (2025).

- Exercise 4.9, p. 90: restored missing example. Individually redundant constraints are 7x1+9x2 >= 300, 5x1+3x2 <= 1500, 2x1+4x2 <= 1000. For nonnegative variables, 7x1+9x2 >= (7/9)(9x1+5x2) >= 3500/9; 5x1+3x2 <= (5/7)(7x1+9x2) <= 9500/7; 2x1+4x2 <= (4/9)(7x1+9x2) <= 7600/9. Maximum objective 2223000/7 at (1900/7,0), since objective <= (1170/7)(7x1+9x2). The UI independently checks each removed inequality using the existing linear solver; this is verification, not a replacement graphical method.
- Section 4.2.1: printed model is feasible at (20,20), already distinguished from a corrected illustrative model. No changes.
- Example 4.2: exact minimum -1/2 at (-1/2,1/6); existing regression retained.
- Exercise 4.4: minimum is unbounded: (t,0) feasible for t>=10 and objective -t. Existing nonlinear candidate status does not certify a minimum; general nonlinear recession detection remains pending. Maximum 8 at (28,18) follows from x1 >= 10+x2^2/18 and -x1+2x2 <= 8-(x2-18)^2/18. Both bounds verified algebraically; no general nonlinear certificate added.
- Reject malformed/nonfinite points and contradictory constant constraints even for nonlinear objectives. Graph framing uses feasible candidates rather than distant infeasible intersections. Nonlinear graph markers explicitly say not certified.
- Existing search procedures preserved. 117 tests run, 115 passed, 2 skipped (Streamlit). No browser validation. Remaining: nonlinear global certificates, equality-region rendering, full exercise coverage and cross-unit validation.
