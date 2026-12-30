# Adaptive recommendation engine

## Academic scope

The mathematical methods and teaching scope follow the supplied chapters of
A. J. Kulkarni, *Optimization Methods and Algorithms* (2025). The ranking is an
application design decision; the reference explains methods and their conditions,
not a universal ranking of them. Accuracy and preservation of problem
constraints take priority over efficiency.

## Selection pipeline

1. Parse the optimization direction, objective, variables, bounds, initial
   coordinates, stopping controls and explicit method instructions. AI may
   assist with an unfamiliar problem statement; locally complete original
   mathematical questions take priority over a rewritten proposal.
2. Establish mathematical eligibility using the domain, continuity, curvature,
   unimodality or derivative bracket, problem dimension, required controls and
   the existing solver's capabilities. Incomplete or incompatible algorithms
   are not silently offered as valid recommendations.
3. Honor supported explicit method requests. Distinguish a bracketing exercise
   from final optimization, a derivative-free request from derivative accuracy,
   and relative percentage accuracy from an absolute derivative tolerance.
4. Rank eligible methods using the evidence below. Show at most three, not
   three invented options. Conditional methods carry their limitation.
5. Execute only the selected deterministic Python solver. Comparisons report
   the actual outcome and criterion, not the model's estimate of runtime or
   iteration count.

## Method-specific decisions

| Scope | Preference and eligibility | Reference |
| --- | --- | --- |
| Introductory problem classification | Identify variables, objectives and constraints; direct the student to a supported numerical workspace. Discrete/combinatorial and multiobjective problems are not silently approximated by unsupported solvers. | Ch. 1 |
| Fixed / variable interval bracketing | Preliminary valley bracket with valid finite search bounds and sample spacing. Prefer fixed for ordinary uniform increments or variable for requested expanding increments/ratio. Not a final optimum. | Ch. 2, bracketing |
| Golden Section / Interval Halving | Continuous unimodal bounded problem. Golden Section normally preferred for derivative-free interval reduction, with Interval Halving available. Both stop at relative width, or a supplied update budget. | §2.1.2.1–2 |
| Bisection / Secant | Valid negative-to-positive derivative bracket for the effective minimized objective. Prefer Bisection when midpoint or endpoint already satisfies the slope and curvature test; prefer Secant when its first estimate satisfies that test (unless the exercise explicitly specifies a generic unimodal interval search). A derivative-residual request requires a derivative-based method. | §2.2 |
| Newton–Raphson | Local scalar initial point with finite derivatives and suitable curvature. No global guarantee; updates may fail outside the domain. Each recorded row is an actual update. | §2.2 |
| Univariate Search / Hooke–Jeeves | Derivative-free local exploration with initial coordinates, step controls and tolerance. Simpler coordinate sweep for scalar searches; pattern acceleration for multivariable exploration. Bounds are not enforced by these implementations. | §2.3.1–2 |
| Steepest Descent / Conjugate Gradient | Conjugate Gradient generally preferred for positive-definite effective quadratics with nontrivial conjugate directions; Steepest Descent if the first gradient is a Hessian eigenvector or no update is needed. Nonlinear local searches are conditional; reject an unavailable initial analytical descent step. | §3.3–3.4 |
| Graphical optimization | Two-variable constrained candidate evaluation. Nonlinear feasibility/optimality can be conditional. Prefer for a feasible-region or corner-point visualization. | §4.1 |
| Simplex | Linear objective and constraints with nonnegative variables and supported model conversion. Prefer for tableau, basis and sensitivity tasks or more than two variables. | §5.2 |

Chapter defaults break ties in the equivalent two-variable linear case:
Graphical in Unit 4, Simplex in Unit 5. User instructions and task evidence
supersede those defaults. Legacy explicitly selected API ranking policies
remain supported for compatibility; the application defaults to adaptive.

## Why the reported cubic is ranked differently

Maximize f(x) = −x³ + 3x² + 9x − 5, on [0, 5], tolerance 0.01.
The maximum is at x = 3 with f(x) = 22. The objective is unimodal on the given
interval. The local recommendation is Golden Section, Bisection, Interval
Halving. Golden Section has no derivative prerequisite; in this regression it
takes 10 interval reductions to x ≈ 3.004065 and f(x) ≈ 21.999901.
Bisection takes 11 evaluations to x ≈ 3.000488 and f(x) ≈ 21.999999.
Its answer has a smaller objective gap but it stops on derivative magnitude,
whereas Golden Section stops on the ratio of the current and initial widths.
Iteration counts alone are not equivalent measures of accuracy.

The rational exercise min x² + 128/x on [2,6] is different: its first midpoint
is the exact minimizer x=4, f=48. Bisection is preferred and completes in one
evaluation. For min (x−3)² over [0,8], the first secant estimate is exactly 3.

## Validation and limitations

The acceptance matrix exercises all nine Unit 2 algorithms, both Unit 3
algorithms, Graphical and Simplex, with minimum/maximum cases, known exact
solutions, multiple tolerances, explicit method requests, fixed counts,
invalid controls/domain/brackets, infeasible/unbounded LPs, conditional local
searches, contradictory mocked AI suggestions and real Streamlit workflows.
The complete existing suite also covers Unit 1 topics, worked steps, visual
order and graph data, navigation/session state, exports and provider transport.

No live provider credentials are needed for the tests. AI-rendered word
problems still require review of coefficients, constraints and input data.
Recommendations are not an exhaustive proof of global optimality, a timing
benchmark, or a guarantee of convergence on every function. Symbolic
properties may remain unknown; nonlinear and local algorithms require care.
The reference graphs and dark theme remain unchanged.

Run from the repository root:

```bash
python -m unittest discover -s tests -v
```


## Question-acceptance hotfix (2026-12-31)

- Chapter 1 remains the learning and modeling workspace. The question assistant can
  route to a numerical workspace (Units 2–5).
- Chapter 2: “starting from”, “initial step size” and “step reduction” are separate
  inputs. For bracketing the increment is delta; for direct coordinate search
  the initial step is alpha and the reduction is delta. Missing numeric
  controls are shown as prerequisites, not silently invented. Declaration order
  in f(v,d) is respected when assigning coordinates; the existing engine and
  report use alphabetical order, so (2,1) in v,d becomes (d=1,v=2).
- Chapter 3: derivative-free requests are offered a transfer to Chapter 2.
  Declared coordinate names are supported in analytical gradient problems;
  the existing default tolerance and iteration limit are explicitly disclosed
  if neither is specified.
- Chapters 4–5: common equation normalization supports Unicode subscript
  variables and implicit products, with existing constraint and linearity
  validation. The solver does not silently drop constraints to fit another
  chapter. Unit 5 retains its nonnegative-variable convention.
- Section 2.3.1–2 of the reference uses the alpha step-size criterion. The
  previously documented safeguarded direct-search variant repeats improving
  sweeps at the same alpha, reduces it additively on no strict improvement,
  clamps the final reduction to epsilon, and checks for progress at that
  final step. Consequently an early optimum candidate is not grounds to skip
  later sweeps. The printed schedule and this implementation are not identical;
  this hotfix does not change the algorithm or claim exact iteration parity.
- An AI response is not authoritative when a local equation and controls can
  be parsed. User-confirmed transcriptions are still necessary for ambiguous
  word problems; the live provider must be checked separately from mocked tests.

Example: minimize (v−4)^2 + 3(d−2)^2 + vd + 10 starting at (v,d)=(2,1).
The exact stationary minimum is (36/11,16/11) with objective 178/11
(the Hessian is positive definite). The derivative-free workspace needs
alpha, delta and epsilon. With user-supplied 0.5, 0.1, 0.01, both direct
methods obtain approximately (v=3.28,d=1.45) and 16.1819.
