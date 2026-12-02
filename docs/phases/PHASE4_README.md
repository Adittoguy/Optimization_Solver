> Historical implementation notes. For current installation, use the root README and `python -m pip install -r requirements.txt` from the project root. Old phase-specific installation commands below are archival.

# Phase 4: Question analyzer

Extract into the OM project root after Phase 3. No existing files are overwritten.
Run `python demo_analyzer.py` or `python -m unittest discover -s tests -v`.
Import `OptimizationAnalyzer` from `optimization_solver.analyzer` and call `analyze(question)`.
`ready` indicates whether required parameters and supported checks pass, not proof of convergence.
For maximization the future engine must negate the objective and restore the objective value.
The analyzer uses English templates and restricted arithmetic, numeric bounds and numeric parameters. General constraints are rejected, not solved. Tuple coordinates follow alphabetical variable order. Unimodality and domain continuity are not certified. Newton selection conservatively requires positive transformed curvature at the initial point. Explicit methods are validated; no algorithm is executed here. Arbitrary prose and implicit multiplication beyond simple numeric coefficients are not supported.
