# Phase 17.3.1 — Offline graphical workspace

Install over v1.1.0 or Batch 1. Run `python -m unittest discover -s tests -v`.

Solve a Unit 4 problem, then edit the algebra form, toggle constraints, inspect intersections or coordinates, and adjust the objective level. Plotly supports drag pan, scroll zoom and toolbar controls. Linear inequality regions are clipped exactly to the viewing square; nonlinear and equality shading is sampled. Visibility does not alter feasibility. The algebra form re-solves the model on submission. The objective slider offsets the numeric level.

The custom UI is not GeoGebra itself. Intersection selection uses dropdowns, point inspection uses numeric inputs; direct canvas construction is not implemented. The viewing extent may need adjustment. Graph traces are regenerated on Streamlit reruns. The new AppTest and previous AppTest were skipped because Streamlit is absent here; run them locally. No existing mathematical algorithm was changed.
