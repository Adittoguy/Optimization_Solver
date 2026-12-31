# Intelligent Optimization Solver v1.4.0 — stable release dossier

**Release date:** 31 December 2026  
**Maintainer:** Aditya Bhaskar Sanap  
**Scope:** local, classroom-ready source distribution; public hosting is deferred pending the professor's approval.

## Release decision

Version 1.4.0 consolidates the accepted improvement cycle after v1.3.0 (26 December 2026). The accepted application, numerical algorithms, dependency specification, dark theme, and tests are frozen at GitHub commit `1c1ad6565045694396d61986ad79941f4e9c62a3`. Only the version metadata and documentation are updated for this release. No external service or hosting has been created.

### What changed since v1.3.0

- Context-aware method suitability and ranking, with at most three eligible options. Explicit valid method instructions take priority.
- More resilient mathematical question entry: copied notation, fractions, initial coordinates, named scalar functions, explicit scalar domains, and word/digit iteration budgets. Unit 3 accepts tolerance-only and fixed-count questions.
- Recovery of missing controls and verified cross-unit question routing without AI inventing numerical inputs. Locally complete original questions outrank AI rewrites.
- Optional, bounded AI interpretation only; deterministic code validates the model, recommends eligible methods, solves and records actual updates. Provider failures have actionable diagnostics; manual solving remains available.
- Consistent input and result layouts; Natural language is the default in Units 2–5. Separate method comparison in Units 2 and 3, first recorded calculation, complete numerical history, graph priority, downloads, and two-variable graphical/Simplex comparison.
- Streamlit state handling, graph labeling and iteration reporting refinements. Keep the corrected Chapter 5 product-mix model without the student-facing discrepancy banner.
- Regression and user acceptance checks across the five units.

See the [changelog](../CHANGELOG.md) for the detailed change history and [recommendation engine](RECOMMENDATION_ENGINE.md) for the ranking rationale.

## Acceptance evidence

| Evidence | Outcome |
|---|---|
| Accepted source commit | `1c1ad6565045694396d61986ad79941f4e9c62a3` |
| Full unittest + Streamlit AppTest suite, configured/mock AI | 226 passed, 0 failures or errors |
| Full suite, AI unconfigured | 226 passed, 0 failures or errors |
| Manual acceptance | Maintainer closed testing on 31 December after confirming the requested examples and edge cases |
| Release-only changes | VERSION, release/readme documentation and guide; no runtime Python, dependency or test changes |
| Live provider | Earlier local acceptance reported working interpretation; final automated tests use mock responses, not real credentials |
| Public hosting | Not deployed; no production load, traffic, browser compatibility or security certification |

The two 226-test runs took 100.949 s and 112.094 s respectively in the accepted development environment. This release carries forward those results because the tested runtime and test files are byte-identical. Packaging verifies source-tree identity, archive integrity and Python syntax; it does not claim a new full regression run or exhaustive mathematical certification.

## Mathematical scope and reference

A. J. Kulkarni, *Optimization Methods and Algorithms* (2025), Chapters 1–5, is the sole academic reference for course methods. Adapted explanations and independent numerical checks are educational implementation decisions. No original textbook PDF is redistributed in the release archive.

The preserved [Chapter 5 audit](phases/PHASE17_4_6_LP.md) documents the product mix correction (RHS 0, optimum (80,20), value 2600), slack/surplus signs, and the Example 1 objective 31.6. The [cross-unit audit](phases/PHASE17_3_6C_VALIDATION.md) records Chapter 1 aquarium ambiguity, direct-search schedule qualifications, Chapter 3 positive-step interpretation and nonlinear graphical limits. These are not guaranteed perfect reproductions of every printed step. A two-phase initialization and certain diagnostics are implementation supplements; explain them as such. For historic development notes, the release dossier and current README supersede old implementation-status statements without erasing the correction history.

## Distribution and installation

Use the standalone ZIP in a separate directory or fast-forward the existing main branch. Do not replace a working checkout's .git or .venv directory. The ZIP includes source code, tests, requirements, license, examples, README, changelog and all documentation. It is a source distribution, not a bundled Python installer or a backup of Git history. Dependencies require installation separately.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit. The accepted version was exercised on Python 3.12; Python 3.10+ is the source-level minimum. Use the local environment that already passed acceptance if available. For a reproducibility check, from the project root run `python -m unittest discover -s tests -v`. No further student-side acceptance round is required for this documentation-only freeze.

## Release gate after professor review

1. Demonstrate the local application using [Professor Demo Guide](PROFESSOR_DEMO_GUIDE.md).
2. Confirm professor approval of course scope, discrepancy register, attribution and permitted public use of adapted question/graph material.
3. Agree on hosting owner, access policy, AI provider, usage/budget limits and support responsibilities.
4. Configure private credentials using [local operation and future deployment readiness](OPERATIONS.md); do not publish secrets.
5. Only after approval, choose and configure hosting, add global abuse controls and perform hosting-specific checks. Until then, keep using the local app.

**Release classification:** stable for the accepted educational local use case; not a claim of public-service production readiness.
