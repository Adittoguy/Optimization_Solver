# Phase 15.6 — Stable local release

Version: 1.0.0 | Date: 05/12/2026 | Maintainer: Aditya Bhaskar Sanap

Baseline: OM_Latest.zip with Phase 15.3, 15.4 and 15.5 patches applied. No numerical or learning implementation changes in this release phase. The maintainer reported all Phase 15.5 acceptance checks passed.

## Installation

Use a Python virtual environment, install `requirements.txt`, run `python -m unittest discover -s tests -v`, then `python -m streamlit run app.py`. Select the desired unit in the sidebar.

The minimum Streamlit version is raised conservatively to 1.51 to support the current width API. The exact locally installed version was not supplied; this is a compatibility floor, not a tested dependency lock.

## Scope and limitations

Nine Unit 1 learning topics and nine Unit 2 algorithms. The release is stable for local educational use, not certified engineering use or public deployment. Crash-box and truss examples are illustrative. Some textbook conventions differ from implementation as recorded in earlier phases. Browser automation, exhaustive input validation and production hardening remain future work. Streamlit is unavailable in the packaging environment.

## Git release

Review `git status` and `git diff`, commit the release files, push the branch, and create an annotated `v1.0.0` tag if it does not already exist. Publish the release archive on GitHub manually. No remote repository changes are made by packaging.
