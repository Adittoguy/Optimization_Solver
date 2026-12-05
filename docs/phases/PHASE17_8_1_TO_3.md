# Phase 17.8.1–17.8.3

Reference: A. J. Kulkarni, Optimization Methods and Algorithms (2025), Chapter 5 pp. 93–94, §5.1 and Chapter 4 graphical method. Chapter 5 assumes nonnegative variables. No academic methods or numerical engines changed.

- Unit 5 accepts explicit mathematical questions using Minimize/Maximize, Subject to and consecutive x1...xn variables. Nonnegative bounds are implicit and disclosed. Nonlinear input, objective constants and arbitrary prose are rejected. Constraints are normalized to <= or equality; equivalent >= rows may appear with reversed signs.
- Unit 4 compares only linear models with explicit nonnegative bounds; implied bounds and unrestricted-variable transformations are not implemented. The comparison button operates on the last solved model.
- Compare status and objective, not identical coordinates (alternate optima). Agreement is a cross-check, not a general proof of correctness.
- Existing Unit 5 graph workspace remains intact. Comparison is automatic in its 2D graph tab. No change to 3D or sensitivity algorithms.
- 134 unittest cases ran, 132 passed, 2 skipped. Live Streamlit browser validation pending. New tests cover parsing, rejection, all two-variable presets, alternate optima and unrestricted-model guard.
