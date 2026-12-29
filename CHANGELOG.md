# Changelog

## Recommendation engine refinement — 2026-12-29

- Rank methods adaptively using mathematical eligibility, task intent and supplied parameters.
- Preserve valid original mathematical inputs from AI rewrites and distinguish actual stopping criteria in comparisons.
- Count real Newton updates even when both tolerance and a maximum iteration count are supplied; preserve the recurrence.
- Expand coverage of minimization, maximization, fixed counts, invalid inputs, local search, constrained models and Streamlit workflows.
- Preserve existing dark theme, graph order, figures and textbook methods.

## 1.3.0 — 2026-12-26

- Integrate the complete five-unit v1.2.0 release into the repository.
- Standardize workspace navigation, equation input, example placement, method ranking and result layout.
- Explain the first actual iteration or candidate evaluation for each available algorithm; retain the numerical history, interactive graphs and downloads.
- Add an optional, server-configured AI interpreter with review and deterministic eligibility filtering, including cross-unit routing. No AI arithmetic or executable AI output.
- Preserve the original optimization algorithms. Record first coordinate-search trials for transparency and preserve inequality orientation in LP equation conversion.
- Format readable, multi-line Python source and add function documentation.
- Add numerical, interpretation and Streamlit regression coverage.

## 1.2.0 — 2026-12-05

- Promote the accepted release candidate with the Unit 1 default landing-page hotfix.
- Refresh README for all five units and document limitations.
- Maintainer reports all local tests passed; manual visual/download checks are not independently confirmed.
- No numerical engine changes.

## 1.2.0-rc.1 — 2026-12-05

- Include Units 4 and 5, shared graphical workspace, Simplex, sensitivity diagnostics, exports and harmonized student-facing UI.
- Use canonical navigation labels in real Streamlit integration tests.
- Add optional clipped 3D constraint boundary planes for bounded full-dimensional feasible solids.
- Regression suite: 141 tests, 139 passed, 2 skipped (Streamlit unavailable). Stable release pending local acceptance.


## 1.1.0 — 2026-12-05

- Add Unit 3 gradient-based learning and solver workspaces, analytical line search, Steepest Descent and Fletcher–Reeves Conjugate Gradient.
- Add Unit 2 learning demonstrations and textbook exercise loaders; harmonize result tabs and mathematical presentation.
- Fix read-only Streamlit widget state restoration and AppTest path resolution.
- Rename Unit 2 and remove personal/academic branding from the application header.
- Freeze accepted Phase 16.8 application code; update release metadata and documentation.
- Maintainer reports all local tests passed; packaging environment passes 84 of 85 tests, with AppTest skipped.

## 1.0.0 — 2026-12-05

- Add Unit 1 learning navigation, interactive laboratories, concise explanations and exercise feedback.
- Separate chart keys from widget keys and adopt Streamlit width syntax.
- Refine visualizations and validate mathematical models and simulated rendering paths.
- Preserve all nine Unit 2 algorithms and existing reporting, analysis and comparison features.
- Update the Streamlit minimum version for the width API, release documentation and version metadata.
- Maintainer reported passing Phase 15.5 local acceptance. Independent browser automation remains pending.

## 1.0.0-rc.1

- Freeze Unit 2 numerical solver baseline with 51 tests. See historical Phase 14.5 release notes.
