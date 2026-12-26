# Mathematical recommendations and graph priority

Source: the five supplied chapters of A. J. Kulkarni, *Optimization Methods and
Algorithms* (2025). Figure references below refer to those chapters. Graphs are
generated from the current input and solver history rather than digitized
copies of the printed pages. This is a presentation and recommendation update,
not a new set of numerical algorithms or a digitization of every illustration.

## Ranking

- AI suggests the mathematical question and candidate methods. Its ordering is
  advisory; the four numerical workspaces use their Python eligibility and
  priority rules, regardless of the AI's order.
- Unit 2: check domain, continuity, unimodality, derivative bracket, initial
  data, dimensionality and method requirements. For the reliability policy,
  prefer eligible bisection, golden section, interval halving, secant, then
  the supported local methods. A first midpoint satisfying the gradient
  tolerance and effective curvature test receives a specific explanation.
  A derivative-free requirement excludes derivative methods.
- Unit 3: conjugate gradient is preferred for a quadratic with a positive
  definite effective Hessian; local/conditional searches are distinguished.
- Unit 4: prefer the two-variable graphical method for the graphical chapter;
  Simplex is eligible only for a supported linear model.
- Unit 5: prefer Simplex for the supported LP model. Graphical optimization
  is available for two decision variables.
- A supported explicit user instruction takes priority over the default order.
  A method named only in AI-generated suggestions does not take priority.
  No more than three methods are presented, and fewer are shown when appropriate.
- These are conservative applicability-based teaching recommendations, not
  guarantees of fastest runtime, convergence, or global optimality.

## Graph mapping and order

| Unit | Main diagrams presented first | Additional views retained afterward |
| --- | --- | --- |
| 1 | Sheet-metal net/folded box and volume curve (Figs. 1.3–1.4); aquarium geometry (1.5); feasible regions, function curves and linear convex region (1.2, 1.6–1.11); Pareto front (1.14); schematic ten-bar truss, beam section and container geometry (1.15, 1.16, 1.19); TSP route (1.17). | Glass area vs height, catalogue-area choices, feasible beam cost, disk/ring experiment, container volume and area surfaces. |
| 2 | Bracketing and interval-search function diagrams (Figs. 2.1–2.4); Newton and bisection objective curves with actual iterates/interval endpoints (2.9–2.10); secant objective plus derivative secants (2.11). | Original derivative-only views, interval histories, objective histories, static exports and method comparison chart. Direct-search contour/surface graphs remain interactive. |
| 3 | Function surface followed by contour for direction and steepest descent (Figs. 3.4–3.11); contour-first for conjugate gradient (3.12–3.13). | Restricted line-search curve, objective-versus-iteration graphs, comparison chart, and conjugate gradient surface. |
| 4 | Feasible region, constraints, candidate/intersection points and objective level (Figs. 4.1–4.6). | Existing point-inspection tools and comparisons are preserved. |
| 5 | Feasible-region and objective-level graph with actual Phase II Simplex corner path (Figs. 5.1–5.9). | Phase II objective history below geometry; existing 3D solid/constraint views remain for three variables, where a two-variable reference diagram is not valid. Sensitivity tables and scenario controls are preserved. |

For source examples with inconsistent printed numbers, the existing corrected
mathematical models are retained. The truss diagram uses normalized bay lengths
and does not assume member lengths, calculate arbitrary weights, or claim a
structural solution. The container and beam schematics show input dimensions
without asserting unspecified construction details. Higher-dimensional models
do not receive a misleading two-variable projection. Supplementary views remain
interactive and are not substituted for source-based diagrams.

## Verification

The tests include deliberately conflicting AI method orders, the rational
function with exact first midpoint, derivative-free and explicit-method
constraints, graph trace data, graph rendering order, recorded Simplex
corner points, and the existing full numerical/Streamlit regression suite.
