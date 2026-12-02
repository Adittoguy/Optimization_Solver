> Historical implementation notes. For current installation, use the root README and `python -m pip install -r requirements.txt` from the project root. Old phase-specific installation commands below are archival.

# Phase 6 — Visualization
Extract into OM after phases 2–5. Install with `python -m pip install -r requirements-visualization.txt`. Run `python demo_visualization.py` and `python -m unittest discover -s tests -v`.
Use OptimizationVisualizer(expression, result). Methods objective(bounds), convergence(), intervals(), derivatives(bounds, order=1), landscape(x_bounds,y_bounds,surface=False) return Matplotlib figures. save(figure,path) writes PNG. Close figures after use. Expression must match result objective; coordinates are alphabetical. Graphs show recorded history, not unrecorded trials. Nonfinite sampled values are masked; sampling cannot guarantee detection of discontinuities. Only one- and two-variable landscapes supported. Existing files are unchanged.
