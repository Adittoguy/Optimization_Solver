# Intelligent Optimization Solver

**A modular Python platform for numerical optimization, symbolic mathematics and interactive algorithm visualization.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white) ![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white) ![Plotly](https://img.shields.io/badge/Visualization-Plotly-3F4F75?logo=plotly&logoColor=white) ![Tests](https://img.shields.io/badge/Tests-139%20passed%20%2F%202%20skipped-blue) ![Status](https://img.shields.io/badge/Status-v1.2.0--rc.1-blue)

Developed by **Aditya Bhaskar Sanap**

**Release candidate 1.2.0:** Units 1–5 are included. Stable release requires the two real Streamlit integration tests and local visual/download acceptance checks to pass.

## Contents

- [Overview](#overview)
- [Features](#features)
- [Supported algorithms](#supported-algorithms)
- [Architecture](#architecture)
- [Technology stack](#technology-stack)
- [Getting started](#getting-started)
- [Usage and examples](#usage-and-examples)
- [Python API](#python-api)
- [Interactive visualization](#interactive-visualization)
- [Project structure](#project-structure)
- [Testing](#testing)
- [Development history](#development-history)
- [Limitations and deployment](#limitations-and-deployment)
- [Roadmap](#roadmap)

## Overview

The Intelligent Optimization Solver is an educational and engineering application that implements nine Unit 2 numerical methods and two Unit 3 gradient-based methods using object-oriented Python, alongside graphical constrained optimization and linear programming. It connects symbolic differentiation, numerical iteration, rule-based question analysis, reporting and interactive visualization in one workflow.

Unlike a chatbot that generates numerical answers as text, this project computes solutions using explicitly implemented algorithms. Users can inspect recorded iterations, understand convergence and download results for further analysis. The application runs locally without an LLM, API key or external computation service once dependencies are installed.

## Unit 1 — Introduction to Optimization

Select Unit 1 in the sidebar to explore nine learning topics: optimization basics, formulation, feasible regions, local/global optima, convexity, continuous/discrete/mixed variables, multi-objective optimization, combinatorial problems and practice exercises. Each topic combines concise explanations, mathematical notation and interactive examples. The laboratories include sheet-metal box, aquarium, production constraints, beam, truss, Pareto and travelling-salesperson examples. Unit 2 remains the default landing page.

## Unit 2 — Single Variable Optimization Methods

The default unit offers Numerical Solver, Learn the Methods, and Textbook Examples & Exercises. All nine existing methods retain their numerical implementations. Learning demonstrations replay recorded solver iterations; Chapter 2 exercises include load-to-solver controls and explicitly labeled illustrative parameters where necessary.

## Unit 3 — Gradient-Based Methods

The same three workspaces cover descent directions, analytical step-size determination, Steepest Descent and Fletcher–Reeves Conjugate Gradient. The solver supports explicit question templates and structured input, symbolic gradient and Hessian, recommendations, method comparison, and Analysis / Iterations / Graphs / Downloads tabs. CSV, Excel and convergence HTML exports are available. Two-variable objectives support contour and surface views.

Example: `Minimize f(x) = x1^2+2*x2^2-4*x1-2*x1*x2 with initial point (1,1) and accuracy 0.09`. The conjugate gradient solution is (4, 2), objective −8, in two updates.

See [Unit 3 solver documentation](docs/phases/PHASE16_5_TO_7.md) and [cross-unit harmonization](docs/phases/PHASE16_7_2.md).

## Features

- Single-variable minimization and maximization, plus multivariable direct search.
- Rule-based natural-language question analysis and structured input forms.
- Explicit method selection or heuristic automatic selection.
- Restricted arithmetic parsing, symbolic derivatives and numerical evaluation.
- Configurable initial points, intervals, tolerances, step sizes and iteration limits, where supported by the selected method.
- Iteration history, convergence status, objective values and final brackets.
- Interactive Plotly graphs with history-row navigation, hover, zoom and rotatable 3D surfaces.
- Matplotlib PNG figures, CSV iteration tables, Excel workbooks and text summaries.
- Session-scoped Streamlit interface and reusable Python API.
- Symbolic function analysis, suitability recommendations and method comparison.
- 21 loadable examples, compact numerical display and recommendation status guide.
- Independent numerical validation using analytical solutions and SciPy.

## Supported algorithms

| Method | Category | Required starting information | Stopping / result |
|---|---|---|---|
| Fixed Interval Bracketing | Derivative-free | Bounds, delta | Sampled valley and bracket |
| Variable Interval Bracketing | Derivative-free | Bounds, delta | Sampled valley and bracket |
| Golden Section Search | Derivative-free | Bounds | Relative interval width |
| Interval Halving | Derivative-free | Bounds | Relative interval width |
| Newton–Raphson | Derivative-based | Initial point | Absolute first derivative and positive curvature |
| Bisection | Derivative-based | Derivative sign bracket | Absolute first derivative tolerance |
| Secant | Derivative-based | Derivative sign bracket | Absolute first derivative tolerance |
| Univariate Search | Coordinate search | Initial point, alpha, delta | Step reduction / iteration limit |
| Hooke–Jeeves | Pattern search | Initial point, alpha, delta | Step reduction / iteration limit |

The Secant implementation uses a bracketed false-position variant. Direct-search methods repeat improving sweeps before reducing the step additively (`alpha -= delta`); Hooke–Jeeves also explores from a pattern extrapolation. These choices may differ from other textbook variants. Bracketing identifies a candidate interval rather than certifying an exact minimizer.

### Mathematical foundations

Newton–Raphson solves the stationarity equation using symbolic first and second derivatives:

$$x_{k+1}=x_k-\frac{f'(x_k)}{f''(x_k)}$$

Golden Section Search uses the ratio $r=(\sqrt{5}-1)/2\approx0.618$ to reduce a search interval. Bisection and the bracketed Secant variant seek a root of the first derivative. Direct-search methods evaluate objective values without requiring derivatives.

Maximization is implemented at the engine level using $\max f(x)=-\min[-f(x)]$. The returned objective value is restored to its original sign; the internal minimization result is retained separately.

## Architecture

The system separates input interpretation, mathematics, numerical algorithms, presentation and exports. All diagrams below use GitHub-renderable Mermaid syntax.

```mermaid
flowchart TD
    U[User] --> UI[Streamlit interface]
    U --> CLI[CLI or Python API]
    UI --> E[OptimizationEngine]
    CLI --> E
    E --> A[OptimizationAnalyzer]
    A --> P[ExpressionParser / SymPy]
    A --> S[MethodSelector]
    A --> E
    E --> R[Algorithm registry]
    R --> M[Nine numerical solver classes]
    M --> P
    M --> O[OptimizationResult]
    O --> ER[EngineResult]
    ER --> T[IterationReporter]
    ER --> V[Matplotlib visualization]
    ER --> I[Plotly interactive visualization]
    T --> D[CSV / Excel / Text]
    V --> PNG[PNG exports]
    I --> UI
    D --> UI
    PNG --> UI
```

### Execution workflow

```mermaid
flowchart TD
    Q[Enter question or structured fields] --> A[Analyze expression and parameters]
    A --> B{Supported and complete?}
    B -- No --> X[Display missing parameters or error]
    B -- Yes --> G{Maximization?}
    G -- Yes --> N[Negate objective]
    G -- No --> M[Dispatch selected solver]
    N --> M
    M --> H[Record numerical iterations]
    H --> C{Stopping criterion or limit?}
    C -- Continue --> H
    C -- Stop --> R[Return result and convergence status]
    R --> S[Restore objective sign if needed]
    S --> V[Analysis / Iterations / Graphs / Downloads]
```

### Object-oriented design

```mermaid
classDiagram
    class BaseOptimizationMethod {
        <<abstract>>
        +solve()
    }
    BaseOptimizationMethod <|-- FixedIntervalBracketing
    BaseOptimizationMethod <|-- VariableIntervalBracketing
    BaseOptimizationMethod <|-- GoldenSectionSearch
    BaseOptimizationMethod <|-- IntervalHalving
    BaseOptimizationMethod <|-- NewtonRaphson
    BaseOptimizationMethod <|-- Bisection
    BaseOptimizationMethod <|-- Secant
    BaseOptimizationMethod <|-- UnivariateSearch
    BaseOptimizationMethod <|-- HookeJeeves
    OptimizationEngine ..> BaseOptimizationMethod : dispatches
    OptimizationEngine ..> OptimizationAnalyzer : analyzes
    OptimizationAnalyzer ..> MethodSelector : selects
    OptimizationAnalyzer ..> ExpressionParser : parses
    BaseOptimizationMethod ..> OptimizationResult : returns
    OptimizationEngine ..> EngineResult : returns
    EngineResult --> OptimizationResult : result and internal_result
    EngineResult --> AnalysisResult : analysis
    IterationReporter ..> OptimizationResult
    OptimizationVisualizer ..> OptimizationResult
    OptimizationVisualizer <|-- InteractiveVisualizer
    InteractiveVisualizer ..> EngineResult
```

## Technology stack

| Technology | Role |
|---|---|
| Python 3.10+ | Core language; classes, dataclasses, abstract interfaces |
| Python AST and regular expressions | Restricted expression parsing and question extraction |
| SymPy | Symbolic expressions and differentiation |
| NumPy | Numerical arrays and visualization grids |
| Pandas | Iteration tables and CSV export |
| OpenPyXL | Excel workbook generation |
| Matplotlib | Static objective, derivative and convergence plots |
| Plotly | Interactive curves, contours and 3D surfaces |
| Streamlit | Browser-based local interface and session state |
| SciPy | Independent reference calculations in validation tests |
| unittest | Automated regression and integration tests |
| Mermaid | Repository architecture and workflow diagrams |

SciPy is a validation dependency, not the numerical optimization engine. No LLM integration is currently enabled.

## Getting started

### Prerequisites

- Python 3.10 or later, with pip and venv available.
- A terminal and modern browser.
- The complete project source through Phase 14.5 (not just this README or an individual patch).
- Internet access for initial dependency installation.

### 1. Open the project root

For an existing local copy on Linux:

```bash
cd ~/Desktop/OM
```

For a GitHub checkout, clone your repository using its actual Git URL, then enter the directory containing `app.py` and `optimization_solver/`.

### 2. Create and activate a virtual environment

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Reuse the existing environment if already created. On Ubuntu, install the appropriate `python3-venv` package if venv is unavailable.

### 3. Install dependencies

Run from the project root:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Run automated tests

```bash
python -m unittest discover -s tests -v
```

### 5. Launch the web application

```bash
python -m streamlit run app.py --server.address 127.0.0.1
```

Open **http://localhost:8501** in your browser. Stop the server with `Ctrl+C`.

### Alternative: command-line interface

```bash
python demo_engine.py
```

Enter a supported optimization question at the prompt. Submit a blank line to exit. The CLI generates reports in the output directory.

## Usage and examples

1. Select **Natural language** or **Structured input**.
2. Load a built-in example or enter your objective and parameters.
3. Select a method or allow automatic selection.
4. Click **Solve optimization problem**.
5. Inspect the Analysis, Iterations, Graphs and Downloads tabs.

Use explicit multiplication (`3*x`), Python-style powers (`x**2`), decimal tolerances and supported parameter names. For multivariable problems, tuple coordinates follow alphabetical variable order. Structured input is recommended when natural-language extraction fails.

### Example library

The following questions use the syntax of the application's built-in examples.

| Method | Example question |
|---|---|
| Fixed bracketing | `Minimize f(x) = 2 - 4*x + exp(x) over [0,2.7] using fixed interval with delta 0.5` |
| Variable bracketing | `Minimize f(x) = 2 - 4*x + exp(x) over [0,2.7] using variable interval with delta 0.5` |
| Golden section | `Minimize f(x) = 2 - 4*x + exp(x) over [0.5,2.61] using Golden Section Search with tolerance 0.001` |
| Interval halving | `Minimize f(x) = (x-3)**2 over [0,5] using Interval Halving with tolerance 0.001` |
| Newton–Raphson | `Minimize f(x) = x**2 + 54/x using Newton-Raphson with initial guess 1 and tolerance 0.01` |
| Bisection | `Minimize f(x) = x**2 + 54/x over [2,5] using Bisection with tolerance 0.01` |
| Secant | `Minimize f(x) = x**2 + 54/x over [2,5] using Secant with tolerance 0.01` |
| Univariate search | `Minimize f(x,y) = (x-2)**2 + (y+1)**2 using Univariate Search with initial point (0,0) alpha=0.5 delta=0.1 tolerance=0.01` |
| Hooke–Jeeves | `Minimize f(x,y) = (x-2)**2 + (y+1)**2 using Hooke-Jeeves with initial point (0,0) alpha=0.5 delta=0.1 tolerance=0.01` |
| Maximization | `Maximize f(t) = 3 + 14*t - 5*t**2 over [0,5] using Golden Section Search with tolerance 0.001` |
| Automatic | `Minimize f(x) = x**2 + 54/x over [2,5] with tolerance 0.01` |

### Worked example

For $f(x)=x^2+54/x$ on $[2,5]$, the analytical minimum is $x=3$, $f(x)=27$. Bisection with tolerance `0.01` returns approximately `x = 2.9990234375`, `f(x) = 27.0000028616`.

```mermaid
flowchart LR
    A[Initial bracket: 2 to 5] --> B[Evaluate derivative at midpoint]
    B --> C[Keep sign-changing subinterval]
    C --> D[Repeat until derivative tolerance]
    D --> E[Estimated minimum near 3]
```

For Hooke–Jeeves, `alpha` is the common initial exploratory step and `delta` is the additive reduction, not a multiplicative shrink factor. A question specifying only initial step and tolerance may need an explicit reduction parameter.

## Python API

Use the engine independently of Streamlit:

```python
from optimization_solver.engine import OptimizationEngine

engine = OptimizationEngine()
run = engine.solve(
    'Minimize f(x) = x**2 + 54/x over [2,5] '
    'using Bisection with tolerance 0.01'
)
print(run.result.solution)
print(run.result.objective_value)
print(run.result.converged)
print(run.result.iterations)

# Destination must not already exist.
paths, warnings = engine.export(run, 'output/example_run', graphs=True)
```

Direct algorithm access bypasses natural-language parsing:

```python
from optimization_solver.methods.hooke_jeeves import HookeJeeves

result = HookeJeeves().solve(
    expression='(x-2)**2 + (y+1)**2',
    initial=(0, 0), alpha=0.5, delta=0.1, tolerance=0.01,
    max_iterations=1000,
)
print(result.solution, result.objective_value)
```

`OptimizationResult` contains `method`, `solution`, `objective_value`, `converged`, `message`, `iterations` and `bracket`. `EngineResult` adds the analysis and internal minimization result. A successful convergence flag is not a proof of global optimality.

## Interactive visualization

The Phase 10 visualization layer reads actual recorded solver history rather than running a second optimization algorithm.

| View | Purpose |
|---|---|
| Objective curve and sampled points | Inspect derivative-free search |
| Highlighted search interval | Observe bracketing and interval reduction |
| Derivative curve and tangent / secant geometry | Inspect derivative-based methods where history permits |
| Contour plot | Explore two-variable search paths |
| 3D surface | Rotate and inspect the objective landscape |
| Convergence graph | Track recorded objective progress |

```mermaid
flowchart LR
    H[Recorded history] --> S[History-row slider]
    S --> P[Plotly figure]
    P --> A[Zoom / hover / rotate]
    H --> C[Convergence figure]
    H --> M[Matplotlib static figures]
    M --> D[PNG download]
```

The Graphs tab includes a history-row slider and, for two variables, a 3D surface option. It shows recorded points, not every unrecorded trial. Plot ranges can extend beyond the original search interval. Maximization static convergence exports use the explicitly labeled negated objective.

### Downloadable outputs

| File | Contents |
|---|---|
| `iterations.csv` | Numerical iteration history |
| `report.xlsx` | Summary and Iterations worksheets |
| `question_summary.txt` | Objective, goal, result and warnings |
| `objective.png`, `intervals.png` | Applicable scalar objective and interval figures |
| `first_derivative.png`, `second_derivative.png` | Applicable derivative figures |
| `contour.png`, `surface.png` | Two-variable landscape figures |
| `convergence.png` | Minimization convergence |
| `convergence_negated_objective.png` | Maximization internal convergence |

Not every method produces every file. Streamlit generates exports in temporary storage and retains bytes in the current session for downloads. Display precision does not change the underlying calculations.

## Project structure

```text
OM/
├── app.py                          # Streamlit GUI
├── optimization_solver/
│   ├── __init__.py
│   ├── analyzer.py                 # Question analysis and method selection
│   ├── engine.py                   # Registry, execution and exports
│   ├── expression_parser.py        # Restricted symbolic expression parser
│   ├── exceptions.py
│   ├── models.py                   # Shared result dataclass
│   ├── reporting.py                # CSV and Excel reports
│   ├── visualization.py            # Static Matplotlib figures
│   ├── interactive_visualization.py # Interactive Plotly figures
│   └── methods/
│       ├── __init__.py
│       ├── base_method.py
│       ├── _common.py
│       ├── _direct.py
│       ├── fixed_bracketing.py
│       ├── variable_bracketing.py
│       ├── golden_section.py
│       ├── interval_halving.py
│       ├── newton_raphson.py
│       ├── bisection.py
│       ├── secant.py
│       ├── univariate_search.py
│       └── hooke_jeeves.py
├── tests/                          # Ten test modules
├── demo_engine.py
├── demo_analyzer.py
├── demo_fixed_bracketing.py
├── demo_remaining_methods.py
├── demo_reporting.py
├── demo_visualization.py
├── requirements.txt
├── docs/
│   ├── AUDIT.md                    # Phase 10.1 cleanup report
│   └── phases/                     # Historical implementation notes
└── README.md
```

Local environments, caches and generated output should not be committed. Suggested `.gitignore` entries: `.venv/`, `__pycache__/`, `*.pyc`, `output/`, `.env`.

## Testing

The v1.1.0 suite contains **85 unittest tests**. Release packaging validation passed 84 tests with one real Streamlit AppTest skipped because Streamlit is unavailable in the build environment. The maintainer reported all Phase 16.8 tests passed locally. The v1.0.0 suite contained 62 tests. The historical Phase 14.5 baseline passed **51 unittest tests** and all 21 built-in examples returned successful solver termination (including bracketing results). Tests cover expression parsing, all nine methods, symbolic variable resolution, question analysis, reports, static plots, engine integration, numerical validation and GUI backend adapters.

```bash
# Full suite
python -m unittest discover -s tests -v

# Numerical validation only
python -m unittest discover -s tests -p test_numerical_validation.py -v

# GUI backend integration only
python -m unittest discover -s tests -p test_app.py -v
```

Validation includes analytical and SciPy comparisons, invalid domains, reversed bounds, invalid tolerances, iteration limits, monotonic functions, boundary minima, non-convex objectives and maximization. The existing suite is not exhaustive and does not provide dedicated browser automation or comprehensive Plotly interaction coverage.

## Development history

| Phase | Implementation |
|---|---|
| 1 | Requirements and architecture |
| 2 | Core parser, models and abstract solver contract |
| 3 | Nine numerical algorithms |
| 4 | Rule-based question analyzer |
| 5 | Iteration reporting and exports |
| 6 | Static mathematical visualization |
| 7 | Central optimization engine |
| 8 | Numerical validation |
| 9 | Streamlit GUI |
| 10 | Interactive Plotly visualization |
| 11 | Mathematical function analysis |
| 12 | Recommendations and result presentation |
| 13 | Method comparison |
| 14–14.3 | Compact UI, examples, graphs and status guide |
| 14.4 | Textbook differences reviewed; algorithm changes deferred |
| 14.5 | Unit 2 release candidate |
| 15.1–15.5 | Unit 1 navigation, labs, fixes, explanations and validation |
| 15.6 | Stable local educational release v1.0.0 |
| 16.1–16.7 | Unit 3 learning and numerical solver |
| 16.7.1–16.8 | Session-state fix, harmonization, branding and integration testing |
| 16.9 | Stable local educational release v1.1.0 |

The project follows modular OOP design, shared result contracts, separate visualization and computation layers, and incremental regression testing. Source functions generally use Python docstrings and Python-compatible C/C++-style documentation headers.

## Limitations and deployment

- The analyzer uses restricted English templates, not general natural-language understanding. Unicode notation, implicit multiplication and arbitrary question wording may fail. Use structured input or the direct API when necessary.
- Newton–Raphson uses absolute derivative tolerance, not absolute step-error tolerance; its current solver is unbounded and may not certify flat minima.
- General constrained optimization and global optimality certification are not implemented. Interval methods require appropriate assumptions, such as unimodality or derivative sign bracketing.
- Direct-search steps use a shared scalar step size and additive reduction. Unequal per-coordinate steps are not supported by the current implementation.
- Interactive landscapes support one or two variables; recorded histories omit some trial evaluations.
- Unit 3 supports unconstrained polynomial objectives of degree at most six and one to ten variables. Positive-ray line search requires a valid improving stationary step; nonquadratic roots may be numerical. No silent conjugate restart or global-optimum guarantee. Maximization minimizes the negative objective; two-variable plots may show that transformed objective.
- The maintainer reported passing Phase 16.8 local tests, including the previously corrected AppTest. Independent full browser verification remains pending. Passing tests does not establish production readiness.
- The restricted AST parser is not a resource-isolated security sandbox. Before public hosting, implement resource limits, timeouts, request validation, rate limiting, logging, dependency review and isolated execution. Do not expose the development server directly to untrusted traffic.

### Troubleshooting

| Symptom | Suggested action |
|---|---|
| `ModuleNotFoundError` | Activate the correct virtual environment and install all requirements. |
| Streamlit command not found | Use `python -m streamlit run app.py`. |
| Question incomplete or unsupported | Load a built-in example or switch to structured input; use explicit arithmetic notation. |
| Invalid domain or no bracket | Check function domain, initial point and derivative signs. |
| No convergence | Inspect method assumptions, tolerance, iteration limit and recorded history. |
| Export directory exists | Choose a new directory for `engine.export()`. |

## Roadmap

- Implement and integrate the remaining syllabus units.
- Unify cross-unit classification and recommendations.
- Improved question understanding (currently on hold; retain the numerical engine).
- Browser-level testing and dedicated visualization regression tests.
- Production security, deployment packaging and website integration.

## Author and academic context

**Aditya Bhaskar Sanap** — M.Tech AIOM, MIT World Peace University.

The numerical methods are based on coursework in single-variable optimization and direct-search techniques. The implementation includes documented adaptations where algorithm conventions differ. This is an educational numerical software project, not a certified engineering optimization package.

## License

See the existing [LICENSE](LICENSE) file.

## Phase 11: Mathematical function analysis

Use **Analyze mathematical function** before solving to inspect symbolic properties. See [Phase 11 documentation](docs/phases/PHASE11_README.md). The recommendation and comparison layers are implemented in Phases 12–13.

### Phase 14 — Compact presentation

See [Phase 14 documentation](docs/phases/PHASE14_README.md) for scientific notation, iteration counts, graph captions, preserved developer JSON and static graph downloads. Apply after Phase 13. Browser verification is required before release.

## Stable release

Version `1.1.0` freezes Units 1–3 for local educational use. See [release notes](docs/phases/PHASE16_9_RELEASE.md) and [changelog](CHANGELOG.md).
