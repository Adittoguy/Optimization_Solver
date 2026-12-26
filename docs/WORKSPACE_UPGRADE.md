# Professional Solver Workspace — v1.3.0

## Design
Unit 1 is the default. The new chapter-independent sidebar Question assistant is available only when an AI provider is configured. Unit 1 remains introductory rather than pretending to have a numerical optimization algorithm. Units 2–5 share a horizontal workspace selector, sidebar example library, algebraic problem inputs, ranked method presentation and result metrics. Unit 5 has an additional Sensitivity tab because it is a distinct course concept.

Up to three locally compatible methods are displayed. For an explicit method request, the requested method is prioritized if the local checks permit it. A conditional local method is explicitly labeled; a bracketing method is labeled preliminary when relevant. The ranking is an instructional recommendation, not a benchmark or global convergence guarantee. Unit 3 has only two methods; the LP and graphical units expose at most two implemented solving methods.

## Worked examples
- Unit 2: method-specific formulas, actual first recorded trial points and derivatives or function values, interval updates, stopping checks; coordinate/pattern search records the actual first exploration trials. The minimized effective objective is identified for maximization.
- Unit 3: actual first gradient, norm, direction, analytical step, necessity/sufficiency and updated point. The complete iteration table remains available.
- Unit 4: the first recorded candidate, active boundaries, constraint residuals, and objective substitution. Graphical optimization is a candidate enumeration rather than a repeated numerical update. For compatible linear input the alternative Simplex method is also available.
- Unit 5: standard-form tableau and its first recorded pivot, entering/leaving variable, ratio test, row operations and updated tableau. The complete tableau history, sensitivity and graphical views remain available. Phase I is distinguished from Phase II.

## AI versus mathematical engine
The optional interpreter proposes a normalized question, a unit and a ranked list of at most three method IDs. It does not provide the answer, compute iterations, execute code or change the mathematical engines. The user confirms the proposed equations before use. On reruns the ranking is filtered against the local method catalog and applicability checks. The ordinary offline solver continues working without any provider or key. See README for environment variables and deployment precautions.

The upstream provider is deliberately configurable rather than hard-coded to a paid model. Mock-based tests exercise valid responses, invalid schemas, missing inputs, unsupported method IDs, confirmation, cross-unit routing and deterministic backend execution. Live provider access requires operator credentials; no live invocation is certified.

## Compatibility
The project uses the saved accepted v1.2.0 project as the base (GitHub main previously held the older two-unit project). Preserved previous history. No optimization recurrence has been replaced. Unit 2 first coordinate trials are read-only reporting metadata. LP equation conversion preserves inequality direction to keep RHS sensitivity meaningful. Python sources are formatted with Black; the test that depended on a single-line widget declaration now checks its AST instead of formatting. Historical mathematical discrepancy notes are retained.

The prior five-unit baseline ran 141 tests successfully in this environment. See the regression result in the release commit and README. Browser screenshot testing requires a working browser binary; backend and Streamlit widget execution are covered by unittest and AppTest.

## Regression outcome
- Python 3.12.16; Streamlit 1.69.0.
- Baseline v1.2.0: 141 tests passed.
- v1.3.0: 156 tests passed, zero failures, zero skips (includes 15 new acceptance tests).
- Python compilation and Black formatting checks passed.
- A real Chromium screenshot run was attempted but the installed Chromium launcher had no executable. Visual pixel-level validation and live API-provider testing remain deployment checks.
