# Intelligent Optimization Solver

**An interactive educational platform for numerical optimization and linear programming.**

![Version](https://img.shields.io/badge/version-1.4.1-blue) ![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white) ![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white)

Developed by **Aditya Bhaskar Sanap**

## Overview

Learn optimization by solving problems, inspecting actual numerical iterations and exploring interactive graphs. The platform covers all five course units. The numerical engine runs locally without an LLM or API key. Optional AI question interpretation proposes a mathematical model and candidate methods; Python validates and ranks the methods, then produces every numerical result.

## Course coverage

| Unit | Features |
|---|---|
| Introduction to Optimization | Formulation, feasibility, local/global optima, convexity, variable types, Pareto and combinatorial learning labs |
| Single Variable Optimization Methods | Fixed/variable bracketing, golden section, interval halving, Newton–Raphson, bisection, bracketed secant, univariate and Hooke–Jeeves direct search |
| Gradient-Based Methods for Nonlinear Problems | Descent direction, analytical line search, steepest descent and Fletcher–Reeves conjugate gradient |
| Graphical Optimization | Two-variable constrained problems, feasible regions, corner evaluation, infeasibility, unboundedness, multiple optima and nonlinear candidates |
| Linear Programming Methods | Standard form, basic solutions, two-phase Simplex, sensitivity scenarios, basis diagnostics, 2D/3D geometry and reports |

Unit 1 opens by default. All workspaces use matching horizontal navigation, labels and control placement. Unit 1 is the introductory learning lab; Units 2–5 provide **Numerical Solver**, **Learn the Methods**, and **Examples & Exercises**. The solver workflow is problem input → analysis and up to three suitable methods → select a method → worked first iteration → recorded iteration table, graphs and downloads. Units 2–5 open in Natural language input by default; Structured input remains available. Units 4 and 5 accept the same objective-expression and constraint-equation fields. Graphical optimization is non-iterative; its worked section demonstrates a candidate evaluation instead. Method explanations and essential analysis appear directly in the workspace. Expanders are reserved for advanced settings and the optional question assistant; examples and recorded Simplex tableaux use focused selection controls.

In Units 2 and 3, use **Method to solve** for an individual solution, or **Methods to compare** and **Compare selected methods** for eligible alternatives. Unit 3 preselects both gradient methods when both are eligible. They use the same confirmed objective, initial point and stopping controls, and display a comparison table plus each method's existing worked steps, iteration history, graphs and downloads. The latest solve or comparison action determines the displayed Unit 3 result.

## Architecture

```mermaid
flowchart TD
    U[User] --> S[Streamlit / UnitNavigation]
    S --> L[Learning labs]
    S --> Q[Optional question interpreter]
    Q --> S
    S --> E[OptimizationEngine]
    S --> G[GradientSolver]
    S --> C[GraphicalSolver]
    S --> P[SimplexSolver]
    E --> A[Analyzer / RecommendationEngine]
    A --> X[ExpressionParser / SymPy]
    E --> M[Numerical method classes]
    G --> X
    C --> W[GraphWorkspace]
    P --> W
    P --> D[LPAdvanced diagnostics]
    M --> R[Results and iteration history]
    G --> R
    C --> R
    P --> R
    R --> V[Tables / Plotly / exports]
```

The numerical engine dispatches independent method classes through a common interface. Gradient, graphical and LP workspaces have their own orchestration. SciPy is used for independent validation and some graphical/LP geometry and status checks; it does not replace the custom Simplex tableau algorithm.

## Installation

```bash
git clone https://github.com/Adittoguy/Optimization_Solver.git
cd Optimization_Solver
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m streamlit run app.py
```

Open http://localhost:8501. On Windows activate with `.venv\Scripts\Activate.ps1` in PowerShell. Existing installations can reuse their environment.

## Try these problems

- Unit 2: `Minimize f(x) = x**2 + 54/x over [2,5] with tolerance 0.01` — minimum near x=3, f=27.
- Unit 3: `Minimize f(x) = x1^2+2*x2^2-4*x1-2*x1*x2 with initial point (1,1) and accuracy 0.09` — optimum (4,2), f=-8.
- Units 4–5: maximize `4*x1+x2` subject to `2*x1+x2<=20`, `7*x1+x2<=49`, `x1,x2>=0` — optimum (5.8,8.4), f=31.6.

Enter the optimization question as written; there is no need to add a request for method recommendations. Units 2 and 3 calculate the ranking when you choose **Analyze and recommend methods**; Units 4 and 5 rank a valid model directly. The optional AI assistant interprets questions, while local mathematical checks determine suitability and the existing Python algorithms perform the solve. Use the built-in examples or structured fields if question parsing fails. Explicit multiplication and supported mathematical templates are recommended. For Unit 5, enter objective and constraints using x1, x2, …; all variables are nonnegative. Read the first worked calculation under **Iterations** and then consult the complete history. Only genuinely applicable or explicitly conditional methods are shown; fewer than three are displayed when appropriate. A supported, explicitly requested method takes priority; otherwise the same confirmed mathematical input produces the same ranking with or without AI.

Unit 2 also accepts fixed-count exercises without a tolerance, for example `Maximize f(x)=2*x^3-9*x^2+12*x+1 with initial guess 0.5 for 3 iterations`. Newton–Raphson is recommended and records three actual updates (x ≈ 0.99984756, f(x) ≈ 6). Bisection, Secant, Golden Section and Interval Halving also accept a supplied iteration count in place of tolerance when their other required inputs are available. The result is a finite-iteration estimate, not a tolerance-based convergence guarantee; exact stationarity or numerical limits may stop the algorithm early. Direct-search methods still require their step-size control and tolerance. AI interpretation must preserve these stopping controls.

Natural-language inputs may use `starting from (0,0)`, `initial step size 0.5`, and `step reduction 0.1`. For coordinate search those are the initial point, alpha, and delta respectively. If a question omits necessary controls, the solver lists suitable methods that need inputs and allows the student to enter only those values explicitly. An incompatible chapter offers a confirmed transfer, without requiring AI. The direct-search method must satisfy its step-size stopping test even if an improved point is found early. Named variables are mapped to the original function-argument order; Unit 2 reports the result in alphabetical variable-name order, with labels.

Copied equation questions support ordinary indexed notation such as `x_1`, `x_{1}`, `x₁`, common LaTeX delimiters around arithmetic, and brace-delimited fractions such as `\frac{128}{x}` within expressions. This is a limited notation normalizer, not a full LaTeX parser. For Unit 3, either a positive tolerance or a requested iteration count is sufficient; when only tolerance is given, the existing 40-iteration safety cap applies and is labeled separately. For example, `Minimize f(x1,x2)=3*x1^2+x2^2 starting from (4,4) with tolerance 0.01` recommends Conjugate Gradient and reaches (0,0) in two updates.

Unit 3 also accepts fixed-count wording such as `Perform exactly two iterations`, `with exactly two iterations`, and `for 2 iterations`. For the same quadratic, explicitly requesting Steepest Descent from (4,4) for exactly two iterations yields (3/7, 3/7) with objective 36/49. No tolerance is invented and this is reported as a fixed-count estimate, not convergence. The original valid question takes precedence over AI rewrites.

## Graph order and method recommendations

For scalar bounded methods, a stated numeric domain (for example `x>0` or `0<x<=6`) is accepted only if the entire supplied finite search interval satisfies every inequality. Two named guesses such as `initial guesses x_0=3 and x_1=5` supply the bracket. For example, `Minimize f(x)=x^2+128/x for x>0 using the Secant method with initial guesses x_0=3 and x_1=5 and tolerance 0.001` gives a seven-iteration estimate of x ≈ 4.000098 and f(x) ≈ 48. The domain remains visible in results and bounded plots. General constraints, unsupported domain notation, and intervals violating a strict endpoint are not silently removed; a valid finite search interval is required. Gradient methods remain unconstrained, and Units 4–5 retain their existing supported constraint classes.

Named scalar questions such as `C(q)=q^3-9q^2+15q+50` also accept corresponding named trial points (`q₀`, `q₁`) and common copied LaTeX spacing. The textbook Secant method (§2.2.3) is a bracketed derivative-root method: both starting derivatives must satisfy the required sign bracket. For this cost example, trials 4 and 4.5 have slopes −9 and −5.25 and cannot form that bracket. The solver reports those derivatives instead of silently replacing the trials or changing methods. With student-supplied trials 4 and 6 and a request for three updates, it returns q ≈ 4.989362 and C(q) ≈ 25.000678 as a fixed-count estimate.

The adaptive recommendation engine checks mathematical eligibility before ranking up to three methods. A valid explicit instruction comes first. For ordinary bounded unimodal exercises, Golden Section is the default interval reduction method; Bisection or Secant is preferred when derivative information gives compelling evidence (such as an exact or tolerance-satisfying first candidate), or when the question specifically requires derivative-based stopping. For example, minimizing x² + 128/x on [2,6] has a stationary first midpoint at x = 4, so Bisection takes priority. For maximizing −x³ + 3x² + 9x − 5 on [0,5] with tolerance 0.01, Golden Section ranks first, Bisection second, and Interval Halving third. In that exercise Golden Section uses 10 reductions and Bisection 11 evaluations, but the two stopping criteria are different.

Comparison tables state each method's actual stopping criterion, observed objective value, iteration count, and completion status. The gradient methods distinguish useful conjugate directions from a one-step steepest-descent case; constrained methods distinguish graphical analysis, tableau/sensitivity tasks, and higher-dimensional LPs. Locally complete original mathematical inputs take priority over AI rewrites; parseable partial Unit 2 inputs are also preserved for manual completion. The ranking is a reasoned teaching recommendation, not a guarantee of globally optimal results or fastest execution. See [recommendation engine audit](docs/RECOMMENDATION_ENGINE.md).

The main method and design diagrams follow the corresponding figures in the five course units. Extra derivative views, objective histories, comparison charts and 3D views remain available after the relevant primary diagrams. See [graph priority audit](docs/GRAPH_PRIORITY_AND_RECOMMENDATION.md) for the mapping to chapter figures and limitations.

## Optional AI question understanding

The local solver requires no external service. To enable the **Question assistant** (sidebar, across units) and AI interpretation inside numerical question input, configure any HTTPS provider offering OpenAI-compatible Chat Completions with JSON object responses.

For local development, create a private `.env` file next to `app.py` **once**:

```bash
cp -n .env.example .env
chmod 600 .env
```

Open `.env` in your local editor and set your existing provider key, model and endpoint:

```dotenv
OM_LLM_API_KEY="YOUR_PROVIDER_API_KEY"
OM_LLM_MODEL="YOUR_SUPPORTED_MODEL_NAME"
OM_LLM_BASE_URL="https://YOUR_PROVIDER_HOST/v1"
```

Then run `python -m streamlit run app.py` as usual. Since v1.4.1, the assistant reads the project-root file automatically, including when started from another working directory. Process environment variables take precedence, even when explicitly empty; unset outdated overrides to use the file. No shell commands are executed and unrelated variables are not exported. The numerical solver remains available without the file.

On Streamlit hosting, set the same variables in the deployment's private secrets or environment configuration. For Streamlit Community Cloud, use top-level secret keys so Streamlit exposes them to the process environment:

```toml
OM_LLM_API_KEY = "YOUR_PROVIDER_API_KEY"
OM_LLM_MODEL = "YOUR_SUPPORTED_MODEL_NAME"
OM_LLM_BASE_URL = "https://api.openai.com/v1"
```

Never commit real API keys; `.streamlit/secrets.toml` and `.env` are ignored. The application reads only its project-root .env, never a parent-directory file. Use [Operations](docs/OPERATIONS.md) for safe configuration and troubleshooting. Choose a model that supports the protocol and JSON responses. The default URL is OpenAI's API endpoint, but no model or account is assumed.

**Workflow:** submit a question explicitly → the model proposes a chapter, mathematical input and method preference (no answer) → the student reviews and confirms the model → local parsers and suitability checks independently rank eligible methods (the provider’s ordering cannot override the mathematical ranking) → the student chooses a method → deterministic algorithms perform every calculation. An unrecognized or unavailable AI response does not prevent manual solving. The LLM is never given solver tools, secrets, or execution privileges. It does not verify textbook fidelity or guarantee that its transcription preserves every condition: the review step is required.

Only the submitted problem and interpretation instructions are sent to the configured provider. Do not enter personal information or confidential material. A per-session ten-second cooldown and response-size/request-time limits are included; for a public deployment configure provider spending limits, rate limiting and access controls appropriate to your traffic. There is no global authentication or quota service in this release.

## Python API

```python
from optimization_solver.engine import OptimizationEngine

run = OptimizationEngine().solve(
    'Minimize f(x) = x**2 + 54/x over [2,5] '
    'using Bisection with tolerance 0.01'
)
print(run.result.solution, run.result.objective_value)
```

## Visualization and reporting

- Recorded iteration histories, objective curves, derivative plots, contours and 3D surfaces.
- Shared GeoGebra-inspired Plotly workspace for two-variable constrained models.
- Feasible solids and optional clipped constraint planes for supported bounded three-variable LPs.
- CSV and Excel reports; additional image, text and HTML exports where supported.

## Project layout

| Path | Responsibility |
|---|---|
| `app.py` | Streamlit entry point |
| `optimization_solver/engine.py` | Unit 2 orchestration |
| `optimization_solver/methods/` | Numerical algorithm classes |
| `optimization_solver/expression_parser.py` | Restricted symbolic expression parsing |
| `optimization_solver/learning/` | Navigation, learning labs, gradient solver and shared graph workspace |
| `optimization_solver/constrained.py` | Constraint model and graphical solver |
| `optimization_solver/linear_programming.py` | LP model and Simplex |
| `optimization_solver/lp_integration.py` | LP input and method comparison |
| `optimization_solver/lp_advanced.py` | Basis sensitivity and 3D geometry |
| `optimization_solver/question_assistant.py` | Optional question transcription and ranked preferences, server-side configuration |
| `optimization_solver/workspace_ui.py` | Shared equation input and recommendation presentation |
| `optimization_solver/worked_steps.py` | First-iteration derivation from recorded solver data |
| `tests/` | Regression and Streamlit integration tests |
| `docs/phases/` | Development history and mathematical audit notes |

## Technology

Python, Streamlit, SymPy, NumPy, SciPy, Pandas, Plotly, Matplotlib, OpenPyXL and unittest.

## Validation and limitations

The accepted application and test code at commit `1c1ad6565045694396d61986ad79941f4e9c62a3` passed all **226 tests** both with mocked/configured AI and with AI unconfigured. The maintainer completed user acceptance on 31 December 2026. Version 1.4.0 froze that accepted application. Version 1.4.1 adds local configuration loading and regression coverage without changing mathematical algorithms or UI workflows: **234/234 tests passed**, including the eight new private-configuration checks; an additional Streamlit file-only smoke check confirmed automatic configuration and manual fallback. Provider requests were mocked. See [release dossier](docs/RELEASE_V1_4_0.md) for the original acceptance evidence, scope, and limitations.

- Convergence is not a general proof of global optimality.
- The offline parser supports explicit mathematical templates. Optional AI normalization can misinterpret a word problem; always confirm its proposed equations and inputs. Unsupported problem classes remain unsupported.
- Unit 5 assumes continuous nonnegative decision variables; Unit 4 does not silently impose these bounds.
- Nonlinear graphical results may be candidates rather than certified global optima.
- Basis sensitivity ranges apply one change at a time to a selected full-rank optimal basis.
- Phase I artificial variables and basis diagnostics supplement the course procedures. The direct-search step schedule differs from the printed schedule; see audit notes.
- GeoGebra-inspired graphs are custom Plotly components, not embedded GeoGebra.

## Academic reference

A. J. Kulkarni, *Optimization Methods and Algorithms* (2025), Chapters 1–5, as supplied in the course. Documented mathematical discrepancies and implementation qualifications are recorded in `docs/phases/`. Independent numerical checks are engineering validation, not additional academic references.

## Release

Version **1.4.1** — 1 January 2027. Configuration-only maintenance update to the stable local educational release. Public deployment is deferred pending professor approval.

- [Release dossier and acceptance evidence](docs/RELEASE_V1_4_0.md)
- [Professor demonstration guide](docs/PROFESSOR_DEMO_GUIDE.md)
- [Local operation, AI configuration and future deployment checklist](docs/OPERATIONS.md)
- [CHANGELOG](CHANGELOG.md) and [v1.3.0 upgrade notes](docs/WORKSPACE_UPGRADE.md).
