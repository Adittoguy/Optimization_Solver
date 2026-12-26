# Phase 17.9 release candidate

Baseline: OM_Latest(1).zip plus cumulative Phase 17.8 patches. No numerical solver engine changes in this phase.

- Integration tests now use UnitNavigation.UNITS rather than obsolete hardcoded labels.
- Optional 3D constraint planes are clipped to a display box and hidden by default. They are not feasible surfaces in their entirety. Only bounded full-dimensional solids receive these planes.
- Full regression suite: 141 tests, 139 passed, 2 skipped; 11.870 seconds.
- Streamlit is not installed in the packaging environment. Local integration and visual checks remain mandatory.
- Existing mathematical audits are retained; no fresh page-by-page source audit was performed in this phase. Previously documented ambiguities and supplemental diagnostics remain.
- Verify navigation and workspace transitions, Unit 5 sensitivity scenario, 3D plane legend, CSV and Excel downloads in the running application.
- Stable tag 1.2.0 only after local acceptance. No deployment or LLM integration.
