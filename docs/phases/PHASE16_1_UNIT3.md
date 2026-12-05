# Phase 16.1 — Chapter 3 foundation

Source: A. J. Kulkarni (2025), Optimization Methods and Algorithms, Chapter 3, pp. 51–79.
DOI: 10.1007/978-981-96-9194-4_3.

Six navigation topics follow the chapter sequence. Definitions are concise paraphrases;
equations, notation and numbered algorithm sequences retain the textbook structure.
The auxiliary line-search notation phi is explicitly used to distinguish the restricted
objective from the original objective.

Coverage: equations 3.1–3.15, figures 3.1–3.13 and tables 3.1–3.4 are the targets
for subsequent implementation. The current phase provides theory, algorithm outlines,
exercise index and table schema, not numerical solvers or figures.

Discrepancies are separately displayed in Unit 3 and recorded in unit3_content.py.
The step-size example has unconstrained optimum 85/37; if [0,1] is imposed,
the restricted optimum is 1. Do not silently clamp. Exact arithmetic is preferred.
The standard Himmelblau formula needs explicit clarification of the printed summation.
The existing stable VERSION is unchanged; this patch is development work.
No dependencies or Unit 1/2 algorithms changed.
