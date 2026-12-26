# Batch 1: 16.2–16.4
Source: Kulkarni (2025), Chapter 3, pp. 51–70. Install over Phase 16.1.

- Introduction: Eq. 3.1 and 3.2 with interactive tangent and objective.
- Section 3.1: both examples, symbolic gradient and dot product, contour and surface.
- Section 3.2: both examples, coordinate substitution, restricted objective, first and second derivatives, positive-ray stationary minimum, line plot.
- Section 3.3: both examples, six-step procedure, nine-column table, selectable iteration, contour, surface and objective history.
- Custom polynomial objectives of degree <= 6, 1–10 variables named x1...xn. Higher degree line roots are numerical; no arbitrary transcendental line search or constrained solver. Strict positive curvature required; flat minima may be rejected. Gradient convergence is not proof of global optimality. Positive step is not capped at 1, consistent with the worked examples rather than the introductory bound. See existing discrepancy panel.
- Corrected examples: dot products 8 and -11.2; step sizes 85/37 and 1/2; steepest descent first steps 1/4 and 5/28. At epsilon .09, 11 and 5 updates respectively. Full precision retained for rational quadratic examples.
- Unit 3 learning UI only; no change to Unit 2 engine. Conjugate gradient and exercises remain pending. Real Streamlit not installed in test environment; mocked UI and Plotly serialization tested.
- Run `python -m unittest discover -s tests -v` and `python -m streamlit run app.py`.
