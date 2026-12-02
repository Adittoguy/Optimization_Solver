> Historical implementation notes. For current installation, use the root README and `python -m pip install -r requirements.txt` from the project root. Old phase-specific installation commands below are archival.

# Phase 8 — Numerical validation

Install `python -m pip install -r requirements-validation.txt` from the project root.
Run `python -m unittest discover -s tests -p test_numerical_validation.py -v` for the new suite or `python -m unittest discover -s tests -v` for all tests.

The suite checks all nine algorithms against analytical solutions or independent SciPy references, including maximization, invalid domains and controls, iteration limits, boundary approximation, nonconvex local minima, flat stationary points and monotonic bracketing failures. No production code is changed. A successful stopping criterion does not certify global optimality; Newton's curvature check rejects flat minima and bounded searches approximate boundary optima. These tests are not a proof of correctness or exhaustive coverage of textbook examples.
