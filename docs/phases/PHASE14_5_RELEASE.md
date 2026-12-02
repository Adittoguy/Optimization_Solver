# Phase 14.5 — Unit 2 release candidate

**Author:** Aditya Bhaskar Sanap  
**Date:** 03/12/2026  
**Version:** 1.0.0-rc.1

## Scope
Freeze the existing nine algorithms, retain the Phase 14.3 interface and prepare a clean source baseline. No algorithm, UI or dependency changes. Textbook-specific changes were deferred by the project owner. Exact textbook iteration fidelity is not certified; direct-search variants may differ, and unbounded objectives have no finite global minimum.

## Verification
- 51 unittest tests passed, zero failures/errors.
- All 21 built-in examples executed successfully through the engine. Bracketing success means a bracket, not a certified optimum.
- Installed numerical dependencies checked: SymPy 1.14.0, NumPy 2.3.5, Matplotlib 3.10.8, pandas 2.2.3, openpyxl 3.1.5, SciPy 1.17.0, Plotly 6.5.2.
- Streamlit was not installed in the verification environment; browser interaction and a fresh dependency installation remain unverified.

## Local acceptance checklist
1. Activate the project virtual environment; run `python -m pip install -r requirements.txt` if needed and `python -m pip check`.
2. Run `python -m unittest discover -s tests -v`.
3. Run `python -m streamlit run app.py`.
4. Load two different examples consecutively; confirm the question changes and stale results clear.
5. Analyze, check the status guide, solve, compare applicable methods, navigate graph iterations and download a report.
6. Test structured input, maximization and a two-variable example.
7. Review `git status` and `git diff` before committing. Tag v1.0.0 only after local acceptance.

## Next milestone
Phase 15: analyze the next unit's supplied syllabus or textbook and implement its algorithms using the existing architecture.
