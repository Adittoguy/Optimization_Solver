# Chapter 5 initial implementation batch
Source: A. J. Kulkarni, Optimization Methods and Algorithms (2025), Chapter 5, pp. 93–118.
- §5.1 Eq. 5.5 and §5.2.3 Example 2: RHS 10 contradicts the stated 80% requirement; use 0, giving (80,20), profit 2600. Printed variant is not silently treated as the same model.
- §5.2.1 p.97: add slack for <=, subtract surplus for >=; printed signs reversed.
- §5.2.2: combinations count candidate bases, not necessarily distinct feasible corners. C(10,5)=252; C(20,5)=15504 assuming standard-form variable count.
- §5.2.3 Example 1: (5.8,8.4), objective 31.6, not 32.6.
- Exercise 1.5: total cost interpretation, not cost per bag; continuous quantities assumed.
- Two-phase artificial-variable initialization is supplemental implementation for >= and equality constraints, not claimed as a chapter procedure. Requires user review. Main tableau follows negative objective coefficient and minimum ratio rule. Bland fallback for repeated bases.
- Sensitivity is scenario reoptimization, including finite-change shadow price for a single changed resource; no allowable range or general marginal dual certification yet.
- Structured input only; natural-language input, full lesson coverage, 3D geometry, exhaustive tableau and browser validation pending. Existing Units 1–4 unchanged except navigation.
- Tests compare all nine model presets with independent SciPy HiGHS, plus standard form, statuses, reference pivots and resource scenario.
