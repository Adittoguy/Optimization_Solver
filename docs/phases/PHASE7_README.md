> Historical implementation notes. For current installation, use the root README and `python -m pip install -r requirements.txt` from the project root. Old phase-specific installation commands below are archival.

# Phase 7 — Central optimization engine
Extract into the OM project root after phases 2–6. No existing files are replaced.
Run `python demo_engine.py` or `python -m unittest discover -s tests -v`.
Example: Maximize f(t) = 3 + 14*t - 5*t**2 over [0,5] using golden section with tolerance 0.001
The engine returns original-sign results and separate internal minimization results. Maximization convergence PNG uses the negated objective (explicit filename); other graphs use the original expression. Bracketing returns a sampled point and bracket, not a certified optimum. Exports create a new directory and refuse to overwrite it. Plot ranges without bounds are inferred from available points. General constraints and arbitrary natural language remain unsupported. Local convergence is not global optimality. Plot failures of expected numerical types are returned as warnings; export I/O failures propagate. Dependencies are those from phases 2–6.
