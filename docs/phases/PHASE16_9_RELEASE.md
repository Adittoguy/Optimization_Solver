# Phase 16.9 — Stable release v1.1.0

Release date: 2026-12-05. Scope: local educational software, Units 1–3.

## Release contents

- Unit 1: formulation, extrema, convexity, feasible regions, variable types, multi-objective and combinatorial learning labs.
- Unit 2: nine existing methods, numerical solver, recorded-iteration learning demonstrations, textbook exercises and loaders.
- Unit 3: descent-direction and step-size labs, Steepest Descent and Fletcher–Reeves Conjugate Gradient, analysis, iteration derivations, comparison, graphs and exports.
- Session-state hotfix, harmonized workspaces, professional application branding and corrected AppTest path.

## Installation

Standalone: extract into an empty directory, create a Python virtual environment, install `requirements.txt`, run `python -m unittest discover -s tests -v`, then `python -m streamlit run app.py`.

Upgrade: back up the existing v1.0.0 or Phase 16.x project, stop Streamlit, extract the cumulative upgrade ZIP into the project root with overwrite enabled, run the same tests and restart. No new dependencies relative to v1.0.0. Do not overwrite unrelated local changes without reviewing them.

## Verification

Reconstructed from the original v1.0.0 archive plus the cumulative Phase 16.8 archive. Release changes are documentation and VERSION only. The maintainer reported all Phase 16.8 tests passed locally. Independent packaging run: 85 discovered, 84 passed, one skipped (Streamlit unavailable), zero failures/errors. See PHASE16_9_TESTS.txt. Python compilation passed. ZIP contents and upgrade equivalence are checked during packaging. No claim of independent browser execution.

## Known limitations

Restricted input grammar and explicit multiplication; Unit 3 polynomial degree <=6, 1–10 variables, unconstrained objectives. Analytical line search may require numerical roots; convergence is conditional. Contour and surface plots are limited to two variables. Convergence HTML is the Unit 3 graphical export. Existing textbook discrepancies and illustrative parameters are documented in previous phase notes. Not production-hardened or a global optimality certificate. No deployment or LLM integration in this release.
