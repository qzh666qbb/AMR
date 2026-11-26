# Analysis Plan

Use the 20 allocated documents as the denominator for document-level
attrition. Use all completed slots as the denominator for injection fidelity.
Do not drop fallback slots or structurally failed documents from those
denominators.

For human quality, report agreement and the intersection pass count from two
independent blinded reviews. Reviewers see source/document pairs but no AMR,
template, score, acceptance flag, detector output, or candidate history.

For baseline detection, report the frozen detector decision for every
human-quality-passing document, TPR, and a two-sided exact 95% Clopper-Pearson
interval. Also tabulate TPR by accepted-slot count without choosing bins after
observing detection: `0--2`, `3--5`, `6--8`, and `9--10`.

Calibration uses 400 fixed human controls and testing uses a disjoint 400
fixed controls. Report threshold, observed FPR, its one-sided 95% upper bound,
and positive TPR. If calibration or parser execution fails, report the missing
endpoint and attrition rather than imputing a detector result.

Costs are reported from the append-only journal at the frozen peak cache-miss
rates, together with provider token usage and reserved exposure.
