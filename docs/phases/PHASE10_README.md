> Historical implementation notes. For current installation, use the root README and `python -m pip install -r requirements.txt` from the project root. Old phase-specific installation commands below are archival.

# Interactive visualization
Install `python -m pip install -r requirements-interactive.txt` and launch `python -m streamlit run app.py`. Back up app.py before replacing it. The Graphs tab adds a history-row slider, derivative geometry for derivative methods, objective samples for bracketing, contour and 3D paths for two variables, and convergence. Static exports remain unchanged. History rows are not individual unrecorded trial evaluations. Plot ranges are illustrative and may include points outside the search domain. No engine or analyzer changes. Browser testing is pending.
