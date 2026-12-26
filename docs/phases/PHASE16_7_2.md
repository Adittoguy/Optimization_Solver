# Phase 16.7.2 — Cross-unit harmonization

Cumulative patch for v1.0.0, includes 16.1–16.7.1.

Unit 2: workspace selector, nine learning demonstrations using existing engine history, Exercise 2 quiz and numerical loaders. Unit 3: four result tabs, parameter table, original objective derivatives, compact displays, result metrics and developer details. Existing numerical engines unchanged.

Textbook Chapter 2 pp. 21–49: paraphrased steps; Golden Section notation clarified, Hooke–Jeeves Eq. 2.4 used rather than inconsistent printed Step 4. Box boundary zero included for numerical search; exercise 2.5 uses illustrative Newton starting point and tolerance; 2.6 uses lower endpoint 0.000001 because original expression is undefined at zero; 2.7 uses numeric pi/2; 2.9 supplies illustrative interval and tolerance. Existing practice examples are not all textbook examples.

Tests: see actual log. Streamlit is unavailable in build environment; actual AppTest is included but skipped here. Run locally with python -m unittest discover -s tests -v. No version bump.
