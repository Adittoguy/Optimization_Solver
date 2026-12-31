# Intelligent Optimization Solver
**Professor demonstration guide | Stable v1.4.0**

**Aditya Bhaskar Sanap** · 31 December 2026  
Academic reference: A. J. Kulkarni, *Optimization Methods and Algorithms* (2025), Chapters 1–5.

## What the project does

A five-unit educational application that turns an optimization problem into a transparent solution: mathematical analysis, suitable method recommendations, a worked first calculation, all recorded numerical iterations, interactive graphs and reports. It is a learning tool, not a black-box answer generator.

**Core principle:** the LLM can help understand a question. The existing deterministic Python algorithms alone compute the numerical answer. The student reviews the model and chooses an eligible method.

## Demonstration in 12–15 minutes

| Time | Show | Main message |
|---|---|---|
| 1 min | Unit 1, convexity or formulation | Identify the optimization problem class. |
| 3 min | Unit 2, scalar rational problem | Eligibility, first calculation, iteration table and comparison. |
| 3 min | Unit 3, same quadratic with both methods | Fair comparison at identical starting point and count. |
| 2 min | Unit 4, constrained maximization | Genuine feasible region and optimal corner. |
| 3 min | Unit 5, Simplex and sensitivity | Tableau pivot and resource/profit scenarios. |
| 2 min | AI interpretation, limitations and Q&A | AI never performs calculations; show safe review. |

## Opening statement

“Sir, I developed this application to help students connect the methods in your book to their actual calculations. Students can enter a problem as written, understand which algorithms apply, see the first iteration step by step, and compare the results and graphs. Mathematical validation and solving are done in Python; AI is optional and used for interpretation.”

**Release status:** accepted for local educational use; 226 automated tests passed in each of two configurations (mocked/configured AI and without AI). User acceptance completed. Public hosting has not been started and requires the professor's approval.

<!-- PAGE -->
# 01 / System architecture

## Explain the flow, not just the technology

| Layer | Responsibility |
|---|---|
| Streamlit UI | Five units, input forms, recommended methods, result tabs. |
| Optional question assistant | Transcribes a question and suggests a chapter/methods; user confirms. |
| Parser and validation | Parse symbols, preserve objective/constraints/controls; reject unsupported inputs. |
| Recommendation logic | Rank mathematically eligible methods; honor a valid request. |
| Solver classes | Execute independent numerical algorithms with the confirmed model. |
| Reporting and Plotly | Render actual steps, iteration history, objective plots, feasible regions and downloads. |

## Explain the object-oriented design

- `OptimizationEngine` orchestrates Unit 2; individual method classes implement the numeric procedures.
- `GradientSolver` / `GradientProblem` handle Unit 3's polynomial model, derivatives and analytical line search.
- `ConstrainedProblem` / `GraphicalSolver` handle two-variable constrained models; `LPIntegration` checks compatible linear models.
- `LinearProgram` / `SimplexSolver` implement model conversion and tableau pivots; `LPAdvanced` handles sensitivity and geometry.
- `WorkspaceUI`, `UnitNavigation`, `WorkedSteps` and the visualization helpers share UI and presentation logic. The source is modular and documented.

## Technology and why

Python for numerical algorithms; SymPy for symbolic derivatives and expressions; NumPy for arrays/matrices; SciPy for independent checks and selected geometry/status operations; Streamlit for the UI; Plotly for interactive graphs; Pandas and OpenPyXL for tabular output. The custom Simplex pivot implementation is not replaced by a generic library call.

## Explain the learning advantage

The first worked step is derived from the recorded solve, not a separately generated explanation. The iteration table then exposes the actual process. Students can reproduce the values manually and understand whether a stopping test was met.

<!-- PAGE -->
# 02 / Units 1 and 2

## Unit 1 — Introduction to Optimization

Open **Learn the Methods** and choose **Convexity**. Explain variables, objective, feasibility, local/global optimum, and how curvature helps select methods. A convex function can have several minimizers; strict convexity provides at most one on a convex feasible domain. The introductory lab is for concepts and problem classification; numerical solvers live in Units 2–5.

## Unit 2 — nine implemented methods

| Method | What it teaches |
|---|---|
| Fixed interval bracketing | Uniform sampling to find a promising valley interval. |
| Variable interval bracketing | Expanding increments to find a promising interval. |
| Interval halving | Reduce the interval using midpoint and quarter samples. |
| Golden section | Reuse an interior sample to reduce a unimodal interval. |
| Bisection | Narrow a valid derivative sign bracket. |
| Secant | Interpolate the first derivative inside a valid bracket. |
| Newton–Raphson | Use first and second derivatives for a local stationary update. |
| Univariate search | Explore coordinate directions using step controls. |
| Hooke–Jeeves | Exploratory moves and pattern moves; refine the step until its stopping criterion. |

Bracketing is preliminary, not a final optimum. The method ranking is determined by mathematical suitability and the task, not a fixed universal order.

## Live scalar demonstration

```text
Minimize f(x)=x^2+128/x over [2,6] with tolerance 0.001.
```

Click **Analyze and recommend methods**. Bisection is preferred because the first midpoint x = 4 satisfies f'(x) = 2x - 128/x² = 0. Also f''(4) = 6 > 0. Solve and show the recorded first calculation, objective f(4) = 48, and graph. Compare with other eligible methods if available.

**Key explanation:** different algorithms stop on different criteria. Do not claim the method with the fewest recorded iterations is always the most accurate or fastest.

<!-- PAGE -->
# 03 / Unit 3 — gradient methods

## Demonstrate a controlled method comparison

```text
Minimize f(x1,x2)=3*x1^2+x2^2 using the Steepest Descent method,
starting from (4,4). Perform exactly two iterations.
```

Analyze; Steepest Descent is ranked first because it was explicitly requested and applicable. Choose **Compare selected methods**, with both gradient methods selected. The two runs use exactly the same mathematical input, starting point and requested update budget.

## First recorded Steepest Descent update

Gradient c = (24, 8) at (4,4); descent direction d = (-24, -8).

Restrict f to the line x + alpha d:

phi(alpha) = 1792 alpha² - 640 alpha + 64

phi'(alpha) = 3584 alpha - 640 = 0, so alpha = 5/28.

Positive phi'' = 3584 confirms the line minimum. The updated point is (-2/7, 18/7). The objective after the first step is 48/7. The second step uses alpha = 5/12.

| Method | Updates | Final point | Objective |
|---|---:|---|---:|
| Steepest Descent | 2 | (3/7, 3/7) | 36/49 ≈ 0.734694 |
| Conjugate Gradient | 2 | (0, 0) | 0 |

Conjugate Gradient uses successive conjugate directions (Fletcher–Reeves). It can reach the minimum of a positive-definite quadratic quickly. For this example, the positive-definite Hessian diag(6,2) establishes a unique global minimum at zero. The app reports exact stationarity conservatively. Steepest Descent completes the requested two updates; it has not converged.

## Show the educational evidence

Open **Iterations** for first-step details and the full table; **Graphs** for contour, surface and objective progression. The same numerical results appear in exports. For a tolerance-only question, Unit 3 supplies a labeled safety iteration cap; for a budget-only question it does not invent a tolerance.

<!-- PAGE -->
# 04 / Unit 4 — graphical optimization

## Live demonstration: feasible region

```text
Maximize 5*x1+4*x2
Subject to
6*x1+4*x2<=24
x1+2*x2<=6
x1,x2>=0
```

The recommended Graphical optimization method evaluates feasible candidate corners. The binding lines intersect at x1 = 3 and x2 = 1.5. Show the algebraic inputs, candidate evaluation, interactive feasible region and objective level line.

| Corner point | Z = 5x1 + 4x2 |
|---|---:|
| (0, 0) | 0 |
| (4, 0) | 20 |
| (3, 1.5) | 21 (maximum) |
| (0, 3) | 12 |

The graphical and Simplex methods agree for compatible linear models. The graph uses the actual objective and constraints; display bounds do not become optimization constraints.

## Three important edge cases

| Case | Example model and correct conclusion |
|---|---|
| Multiple optima | Max 2x1+4x2, x1+2x2<=8, x1<=6, x2<=3, nonnegative. Z=16 along the segment (6,1) to (2,3). |
| Infeasible | x1+x2<=4 and x1+x2>=7. No feasible point or finite optimum. |
| Unbounded objective | Max 3x1+2x2, x1-x2<=4, nonnegative. No finite maximum. |

These are distinct conditions: an unbounded feasible region can still have a finite optimum for an objective. For nonlinear two-variable models, the solver can generate feasible boundary/stationary candidates; it does not claim general global certification.

<!-- PAGE -->
# 05 / Unit 5 — Simplex and sensitivity

## Live three-variable example

```text
Maximize 5*x1+4*x2+3*x3
Subject to
2*x1+3*x2+x3<=5
4*x1+x2+2*x3<=11
3*x1+4*x2+2*x3<=8
x1,x2,x3>=0
```

Simplex is the applicable implemented solving method for this three-variable model. Show the standard form, initial tableau, entering variable x1, minimum nonnegative ratio, pivot and row elimination. The final decision vector is (2, 0, 1), objective 13 and slacks (0,1,0). Two pivot updates are expected. A supported bounded three-variable model can be visualized as a feasible solid; it is not solved by merely inspecting a 3D plot.

## Sensitivity example from §5.2.4

```text
Maximize 40*x1+50*x2
Subject to
x1+2*x2<=40
4*x1+3*x2<=120
x1,x2>=0
```

Solve, then use **Sensitivity**. Change one scenario from the original data and explain the resulting optimal value and point.

| Scenario | Optimal (x1, x2) | Profit |
|---|---|---:|
| Original | (24, 8) | 1360 |
| First RHS 40 -> 50 | (18, 16) | 1520 |
| Profit coefficients 60, 80 (original RHS) | (24, 8) | 2080 |

Sensitivity reoptimizes each scenario; basis ranges apply only under their stated one-change, selected-basis conditions. The original solution stays intact. For greater-than/equality constraints, the implementation can initialize with Phase I artificial variables and then Phase II. This is a supplemental computational initialization, not a claim that every step is printed in the reference.

<!-- PAGE -->
# 06 / AI and recommendation engine

## What is intelligent about the solver?

A student enters the problem as written, without adding “recommend the best method.” Supported mathematical questions can be analyzed locally. The optional LLM can help translate a word problem into equations and extract the goal, variables, starting guesses, constraints and stopping values. It can suggest a suitable unit and candidate method IDs.

**Review is mandatory:** use the proposed equation only after confirming the coefficients, signs, domain, coordinates and iteration requirements. The local engine's suitability and method ranking have priority over the model's ordering. The LLM is not an arithmetic solver, code executor or source of textbook authority.

## Ranking example

```text
Maximize f(x)=-x^3+3*x^2+9*x-5 on [0,5] with tolerance 0.01.
```

Expected local order: Golden Section, Bisection, Interval Halving. Exact maximum is at x=3, f=22. The observed comparison on the accepted solver:

| Method | Value of x | Objective | Iterations |
|---|---:|---:|---:|
| Golden Section | 3.004065 | 21.999901 | 10 |
| Bisection | 3.000488 | 21.999999 | 11 |

Golden Section satisfies a relative interval-width criterion; Bisection satisfies a derivative-magnitude criterion. These iteration counts do not mean identical precision. Explicit valid method instructions override the default order. A count-only exercise must not be converted to a tolerance-only one.

## Why not ask the LLM for the answer?

Deterministic methods can be checked against formulas, stopping conditions and independent reference values. LLMs may alter a constraint or return plausible but incorrect arithmetic. This separation reduces risk, keeps the offline solver available and preserves the instructional procedure.

<!-- PAGE -->
# 07 / Academic scope and likely questions

## Core answers to prepare

**Is this an AI mathematical solver?** No. It is an AI-assisted interface to deterministic optimization algorithms. The optional model interprets text. Python performs and records each calculation.

**Are the methods fully from the book?** Course scope and the primary methods follow the supplied Chapters 1–5. Some printed numerical inconsistencies, ambiguities and implementation supplements are documented. The application does not claim a verbatim or exhaustive reproduction.

**Why can the recommendation differ from the exercise?** A valid explicitly requested method takes priority. Otherwise ranking checks the objective, constraints, domain, starting data, derivative availability, curvature and task. Fewer than three options are shown if fewer are eligible.

**Why might a solver run past a promising point?** An improvement or pattern candidate does not itself prove convergence. The method must satisfy its stopping condition, exact stationarity or its defined iteration limit. Do not invent extra iterations after exact stationarity.

**Can it solve arbitrary optimization problems?** No. Unit 2 and 3 have method-specific domain and derivative requirements; Unit 3 handles supported unconstrained polynomials. Unit 4 supports two-variable finite polynomials of degree up to two. Unit 5 models continuous nonnegative linear programs. General integer, arbitrary nonlinear constrained and multiobjective algorithms are not silently substituted.

## Important documented qualifications

- Chapter 1: aquarium height ambiguity (10 vs 100) remains a documented source ambiguity; do not claim an author-confirmed correction.
- Chapter 2: direct-search sweep reduction schedule differs from literal printed wording. Bracketed Secant requires a valid derivative sign bracket. The source and audit explain these choices.
- Chapter 3: the positive line step interpretation follows the worked example rather than silently capping at one. Stationarity alone does not certify a minimum.
- Chapter 5: stated 80% product-mix condition implies RHS 0; product mix optimum (80,20), profit 2600. Correct slack/surplus signs are retained. The explanatory banner was removed from the UI, not from the audit.

These are useful professor discussion points, not hidden changes. See the repository's archived mathematical audit documents.

<!-- PAGE -->
# 08 / Final presentation and handover

## Before meeting the professor

1. Open your accepted local project and activate its existing virtual environment.
2. Ensure you have the stable source (VERSION = 1.4.0). Start the app:
```bash
python -m streamlit run app.py
```
3. Keep the five worked questions in this guide ready to paste. Demonstrate manual solving first. If the optional AI is configured and the provider is available, demonstrate interpretation and review afterward.
4. If the provider is unavailable, continue manually; do not give out the key or change the math to fit a model response.
5. Show the README, release dossier and audit references if asked. Explain your actual work and test evidence honestly.

## Quality evidence

| Item | Evidence |
|---|---|
| Automated regression | 226/226 with mocked/configured AI; 226/226 without AI. |
| Manual acceptance | Maintainer confirmed key workflows and closed testing. |
| Release freeze | v1.4.0 documentation/version only; accepted numerical and UI code unchanged. |
| Known limits | Parsing and problem classes bounded; global optimum not generally proven for nonlinear local methods. |
| Deployment status | Not deployed; professor approval required. |

## What you should ask Sir

- Are the academic scope, graph order and mathematical qualifications acceptable?
- Is there a preferred way to present documented printed inconsistencies to students?
- May the application be hosted publicly, and under what attribution and access conditions?
- Who will own hosting/API credentials, usage limits and maintenance?

**Closing statement:** “The stable local version is complete, Sir. I would like your review before we make it publicly accessible. The solver remains usable without AI, and the mathematical implementation is transparent and independently checkable.”

Source: A. J. Kulkarni, *Optimization Methods and Algorithms* (2025), Chapters 1–5, supplied course material. See README, RELEASE_V1_4_0.md, OPERATIONS.md and docs/phases for engineering evidence and detailed discrepancies.
