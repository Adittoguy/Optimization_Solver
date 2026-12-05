# Phase 15.2.1
Separate chart keys from slider keys; migrate chart/table width arguments to the current Streamlit API. Introductory slider defaults are initialized only in session state. Other learning controls use normal Streamlit lifecycle and may reset when leaving a topic. Requires a Streamlit version supporting width on plotly_chart and dataframe. Browser testing remains local.
