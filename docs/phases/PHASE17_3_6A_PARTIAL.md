# Phase 17.3.6A — Partial accuracy audit

Primary source: supplied Chapter 2, pp. 43–48, sections 2.3.1–2.3.2.

- Both coordinate methods explicitly permit equal objective values in Step 2. The shared implementation previously required strict improvement. Corrected to non-increasing acceptance; pattern acceptance remains strict. Equal-only sweeps reduce the step to avoid indefinite plateau traversal.
- Stopping message now states the step-size criterion rather than claiming absence of improvement or global optimality.
- Outstanding fidelity discrepancy: section 2.3.1 Step 4 reduces the step after every sweep; the existing solver repeats strictly improving sweeps at the same step. Changing this to the printed schedule caused three existing optimum-proximity tests to fail (the finite schedule travels only 1.51 from zero for the tested parameters). Retained existing schedule pending explicit approval; do not claim exact textbook fidelity. Section 2.3.2 prose/Eq. 2.4 and printed Steps 4–5 also differ; pattern sequencing remains unaudited.
- Table 2.10: for f=10-x1+x1*x2+x2^2, f(1.5,3.5)=26, but f(1.1,3.1)=21.92; f(0.8,3.1)=21.29 is less than 21.92, contrary to printed comparison. Function is unbounded below along x2=0, x1 tending to positive infinity. No global minimum should be claimed.
- New tests cover positive/negative ties and plateau termination. Full suite: 107 run, 105 passed, 2 skipped. No browser verification. Unit 1 and remaining Unit 2 algorithms not fully audited in this patch.
