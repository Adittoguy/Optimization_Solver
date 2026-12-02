> Historical implementation notes. For current installation, use the root README and `python -m pip install -r requirements.txt` from the project root. Old phase-specific installation commands below are archival.

# Phase 9 — Local GUI

Author: Aditya Bhaskar Sanap | 01/12/2026

Extract this patch into the OM project after phases 1–8. Activate the project's virtual environment, then run:

```bash
python -m pip install -r requirements.txt -r requirements-reporting.txt -r requirements-visualization.txt -r requirements-validation.txt -r requirements-ui.txt
python -m unittest discover -s tests -v
python -m streamlit run app.py --server.address 127.0.0.1
```

Open http://localhost:8501. Select an example and click Load example, or type a question. Structured input supports explicit methods, automatic selection, bounds or initial point, tolerance, step parameters and iteration limit. Use expressions such as `x**2+54/x`. Click Solve, inspect Analysis, Iterations, Graphs and Downloads. Results are retained in the current browser session; exports are generated in temporary storage and held in memory for download. No existing files are replaced. Stop with Ctrl+C.

The solver is local, rule-based and does not require an API key. Install dependencies before offline use. Only use trusted local inputs; this is not a hardened public web service. General constraints, global optimality certification and landscapes beyond two variables are not supported. Bracketing returns a sampled point and bracket, not an exact optimum. Symbolic derivatives are shown, not full handwritten derivations. Maximization convergence uses the negated objective as in Phase 7. The analyzer supports limited question grammar. Coordinates follow alphabetical variable order.

Validation: all 43 backend and adapter unittest tests passed in the build environment, including all eleven example questions and PNG/Excel downloads. Streamlit itself was unavailable in that environment and installation failed, so browser rendering and widget interactions require local verification. Existing CLI remains available via `python demo_engine.py`.
