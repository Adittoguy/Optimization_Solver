# Phase 15.1 — Multi-unit navigation

Baseline: Optimization_Solver_Unit2_v1.0.0-rc.1. The existing solver body and algorithms are unchanged. Unit 2 remains the default; Unit 1 appears above it in the sidebar. Unit 1 topic registry follows Chapter 1 of A. J. Kulkarni's Optimization Methods and Algorithms (2025). The quadratic demonstration is illustrative, not a verbatim textbook exercise. Remaining topics are explicitly marked pending.

Apply the patch from the project root. Run `python -m unittest discover -s tests -v`, then `python -m streamlit run app.py`.

Manual acceptance: switch to Unit 1; move both sliders; select another topic; switch to Unit 2; load an example, analyze and solve; switch away and back and check saved question/results. Keyed question, input mode, learning controls and method selections are retained; unkeyed widget settings may reset. Streamlit browser behavior has not been verified in the build environment because Streamlit is not installed. No new dependencies.
