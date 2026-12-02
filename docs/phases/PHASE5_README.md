> Historical implementation notes. For current installation, use the root README and `python -m pip install -r requirements.txt` from the project root. Old phase-specific installation commands below are archival.

# Phase 5 — Reporting
Install with `python -m pip install -r requirements-reporting.txt`. Run `python demo_reporting.py` and `python -m unittest discover -s tests -v` from OM. Reports are written to output/. CSV contains iteration history; Excel contains Summary and Iterations. Precision affects display, not stored numbers. History rows are not necessarily function evaluations. Tuple coordinates are serialized as text. Existing output files with the same names are replaced. No existing solver files are modified.
