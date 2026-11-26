# Coherent Injection Pilot 1 Conclusion

Status: **negative result; stopped before auxiliary review or detection.**

The frozen run ended at slot 4 after that slot used all 50 attempts without a
strict acceptance. The result records:

- 72 complete provider calls: one identity probe and 71 generation calls;
- 4 accepted slots and 1 exhausted slot;
- 0 fallback slots;
- 0 uncertain or invalid calls;
- USD 0.0123930 at peak-price accounting;
- 0 captured logger warnings, Python warnings, stderr diagnostics, or local
  parser/scorer exceptions across all 71 candidate traces.

The first four accepted sentences formed a consistent editorial setup and had
target S2Match scores `0.950160`, `0.950160`, `0.750000`, and `0.764706`.
Slot 4 repeatedly generated natural topic-conditioned explanations whose
additional roles or clauses did not match target template 14. The highest
rejected score was `0.742857`, below the frozen `0.75` threshold.

No rejected candidate was rounded up, selected as fallback, edited, or moved
to another slot. The ten-sentence document was not completed, the two
auxiliary reviews were not called, and baseline detection is prohibited for
this experiment.

Manifest SHA256:
`47499dc4334332e42105ef2dcc3543cd3470ea05fa6d8a1814cb94a59001736f`

Result SHA256:
`1cafd7b20e811c91c9de5d49cfbe0058d2928935dea4a193b832fe3807dad329`
