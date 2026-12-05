# Phase 17.7.2 — Unit 4 workspaces

Added independent Numerical Solver, Learn the Methods and Examples & Exercises routes. Seven lessons use Chapter 4 sections 4.1–4.3 and Exercises 4.5/4.9. Existing corrected reference presets and GraphWorkspace are reused. The printed infeasible example is explicitly distinguished from the corrected demonstration; the parallel constraint in section 4.3 is equation 4.18. No solver or graph engine changes. Exercises 4.3 and 4.4 support both goals. Existing numerical solver remains the default.

Validation: 132 unittest tests, 130 passed, 2 skipped (Streamlit unavailable). New tests exercise routing and real solver results with mocked UI; live browser testing remains necessary. Existing exercise presets are reused; this patch does not add conceptual exercises 4.6/4.7 or new redundancy analysis controls.
