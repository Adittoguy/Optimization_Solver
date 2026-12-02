# Phase 14 — Presentation and integration

Apply after Phase 13. No new dependencies or solver algorithm changes.

- Shared compact formatting: default six decimal places; scientific notation below 1e-4 or at/above 1e6, and whenever fixed rounding would hide a nonzero value. Plain-text `2e-17` means 2 × 10^-17.
- Display-only tables use strings; numeric sorting is not guaranteed. CSV retains original numeric history; Excel numeric cells retain values with compact number formats. Coordinate strings in summaries are presentation values.
- Iterations count recorded outer-loop steps: sample steps for bracketing, interval updates for interval methods, derivative checks for Newton/Bisection/Secant, sweeps for direct search. Endpoint termination can have zero iterations. Counts are not function evaluations.
- Graph captions, compact ticks and hover values, recorded iteration tables, optional original JSON, collapsed static images with downloads.
- Existing symbolic expressions and raw developer data are intentionally not rounded. Plotly general-format ticks may use scientific notation at different thresholds than tables. Input controls retain their existing precision. No PDF exporter exists.
- Existing recommendation heuristics, parser limitations and stopping criteria remain. Browser testing requires local Streamlit installation.

Run `python -m unittest discover -s tests -v` and `python -m streamlit run app.py`.
