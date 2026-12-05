# Phase 17.7–17.9 partial completion checkpoint

Chapter 5 is the sole academic reference. Added basis-count explanation, pivot explanation, applicability table, reference sensitivity scenarios and a 3D basic-point plot. Existing numerical engines unchanged. Independent HiGHS checks for Exercise 1.6 and 1.7: baseline 5850 at (195,0), changed resources 6300 at (210,0), changed profits 9750 at (195,0). Average resource change 1.5. Gears labour change 1520, profit change 2080. Section 5.2.3 candidate count C(10,5)=252, not 120. Table 5.11 bush revenue 120 conflicts with prose and Eq 5.18; retain 50. Candidate basis counts assume standard-form variable count and independent equations.

Pending: natural-language input, full comparison/export expansion, marginal sensitivity ranges, live Streamlit testing, exhaustive reference validation. No stable version bump. 3D plot shows basic points only, not a solid. Existing tableau CSV retained.
