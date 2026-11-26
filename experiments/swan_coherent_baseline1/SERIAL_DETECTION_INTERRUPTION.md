# Serial Detection Interruption

The first local `detect` invocation was manually interrupted before it wrote
`detection.json` or any failure artifact.

The frozen implementation called the official string-level S2Match helper for
all 500 unit/bank pairs. That helper reloads the same 347 MB frozen GloVe file
for every pair, making the run unnecessarily slow. No provider request,
selection decision, text change, score artifact, or detector result occurred
during the interrupted invocation.

Detection was moved to the separate
`swan_coherent_baseline_cached1` experiment. That experiment freezes a
single-load implementation and requires exact numerical agreement with the
official helper on three fixed pairs before computing the complete matrix.
