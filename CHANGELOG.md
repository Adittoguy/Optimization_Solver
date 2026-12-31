# Changelog

## 1.4.1 — 2027-01-01 — automatic private AI configuration

- Automatically read project-root .env settings in the optional question assistant. Explicit process environment values take priority, including empty values used to disable AI.
- Read only the three supported settings, without shell execution, variable interpolation, global environment mutation or credential logging. Missing or unreadable files retain manual solving.
- Include an empty-key .env.example, python-dotenv dependency and configuration tests; update local operation instructions. Numerical methods, ranking and UI workflows are unchanged.
- Complete regression suite: 234/234 passed with AI disabled by default and mocked provider tests; separate Streamlit file-only configuration smoke check passed. No live provider credentials were used.
- Deployment remains deferred pending professor approval.

## 1.4.0 — 2026-12-31 — stable local release

- Freeze the accepted five-unit application at commit `1c1ad6565045694396d61986ad79941f4e9c62a3`, including all improvements below since v1.3.0.
- Carry forward the two accepted 226/226 regression runs (mocked/configured AI and no AI); user acceptance closed on 31 December.
- Publish version metadata, release dossier, local-operation and secure configuration guidance, and a professor demonstration guide. Runtime Python, dependencies, mathematical algorithms and regression tests are unchanged.
- Public deployment remains explicitly deferred until professor approval. This is an educational local release, not production-service certification.

## Constrained workspace input defaults — 2026-12-31

- Default Units 4 and 5 to Natural language input; retain the structured equation fields as an explicit choice.
- Remove the Unit 5 product-mix sales-condition banner. Keep the corrected model and the mathematical discrepancy register in the existing Chapter 5 audit documentation.
- Verify both input modes and the unchanged product-mix optimum using Streamlit integration tests.

## Gradient method comparison controls — 2026-12-31

- Give Unit 3 the same dedicated method comparison selection and button as Unit 2 instead of hiding comparison in the individual method dropdown.
- Preselect both gradient methods when eligible, disable incomplete comparisons, and preserve explicitly requested individual methods, shared stopping controls, detailed results and charts.
- Show the computed point alongside objective, iteration count, gradient length, stopping criterion and status; test the reported fixed-count example and stale-result handling in Streamlit.

## Fixed-count gradient question acceptance — 2026-12-31

- Accept ordinary iteration-count instructions, including “Perform exactly two iterations” and “with exactly two iterations,” with sentence punctuation and explicit gradient method instructions.
- Preserve the requested method and fixed count from a locally complete original, and reject AI rewrites of narrative questions that alter a requested count or tolerance.
- Verify the reported Steepest Descent question with exact rational arithmetic and both AI-mocked and manual Streamlit workflows. Numerical algorithms are unchanged.

## Named engineering questions and Secant precondition diagnostics — 2026-12-31

- Recognize named scalar objectives such as C(q), named initial trial pairs such as q₀ and q₁, and limited LaTeX spacing/connectors used in copied engineering questions.
- Preserve the validated domain, stopping controls and original starting guesses even if AI proposes different values.
- Report the actual derivative signs when named Secant trials do not bracket the required stationary point. Do not treat an invalid pair as arbitrary search bounds for another method.
- Preserve the bracketed Secant algorithm of Section 2.2.3; unrestricted two-point Secant is not introduced.
- Add regressions for the reported water-pump cost question, a corrected bracket, AI preservation and real Streamlit solve gating.

## Scalar-domain question acceptance and automatic recommendations — 2026-12-31

- Accept common brace-delimited LaTeX fractions (including nested fractions) in supported mathematical expressions and recognize two separately named scalar starting guesses as the search bracket.
- Validate explicit numeric scalar inequalities against the entire supplied finite search interval, including strict endpoints. Keep search methods that cannot enforce the bounds ineligible, preserve the original domain in the result, and keep interactive graphs within the verified interval.
- Reject unsupported or additional restrictions rather than stripping them. The supported scope is finite bounded single-variable search, not general nonlinear constrained optimization.
- Make the automatic recommendation workflow explicit: enter just the mathematical question, and the application ranks up to three eligible methods without an appended request. Retain student review of AI proposals and explicit method instructions.
- Add deterministic and Streamlit regression tests for the reported Secant question, domain safety, shared fraction notation and recommendation behavior across numerical units.

## Presentation cleanup — 2026-12-31

- Remove developer-only detail panels and separate mathematical clarification expanders from student-facing workspaces; retain the mathematical corrections in the supporting content and documentation.
- Show method explanations and basic solutions inline, consolidate example selection and recorded Simplex tableau navigation, and remove duplicate graph/download panels.
- Keep only functional advanced settings and the optional question-assistant expander. Preserve numerical methods, examples, worked steps, warnings, interactive graphs and downloads.
- Add UI regression coverage across all five units and check that every recorded tableau remains accessible.

## Copied mathematical notation and optional gradient stopping controls — 2026-12-31

- Accept common copied LaTeX math delimiters, indexed variables, simple numeric exponent braces, multiplication and inequality notation in the numerical question workspaces.
- Recognize natural gradient-question punctuation, the phrase "with a tolerance of", and standalone trailing method-recommendation requests.
- Treat a supplied positive gradient tolerance as sufficient without a user-specified iteration limit; label the existing 40-iteration cap as a default safety limit.
- Reject unsupported restrictions and conflicting controls; do not clear unrelated missing information or change supplied stopping values in AI proposals.
- Add unit and real Streamlit tests reproducing the reported question and a provider's erroneous missing-iteration response.

## Configuration-independent navigation tests — 2026-12-31

- Isolate lightweight mock navigation tests from the developer's optional live LLM configuration.
- Test navigation with the assistant both enabled and disabled, including retention of saved questions and no provider call on ordinary render.
- No production solver, UI or API configuration changes.

## Question acceptance and recovery hotfix — 2026-12-31

- Recognize ordinary starting-coordinate wording, separate initial step size (alpha) from additive reduction (delta), and preserve declared coordinate order and unambiguous implicit products.
- Keep locally parseable mathematical models authoritative even when controls are missing. Offer up to three conditional methods with explicitly missing numeric inputs, and require the student to supply the values before solving.
- Offer confirmed cross-unit routing for explicit numerical methods and derivative-free questions; preserve mathematical restrictions through the transfer. Unit 1 remains the conceptual workspace.
- Accept named gradient variables in declared order and ordinary starting-point wording; disclose the existing gradient defaults when neither accuracy nor count is supplied.
- Share normalization of subscript notation and implicit mathematical products with constrained chapters. Preserve the established direct-search iteration schedule and explain why attaining a candidate does not stop the method.
- Regression tests reproduce the reported direct-search and incomplete engineering questions, numerical results, AI misrouting, and real Streamlit recovery.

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
