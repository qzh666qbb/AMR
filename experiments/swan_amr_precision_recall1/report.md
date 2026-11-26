# SWAN AMR-composition precision/recall decomposition

> 2026-09-18 ERRATUM: evidence_class=`synthetic_scorer_diagnostic`.
> original=T(R(s)); composition=T(D(raw components)); reparse=T(R(merged text)).
> D is synthetic, not gold AMR or a natural-text parser counterfactual.
> These precision/recall values measure soft graph alignment. They do not
> establish a dominant normalization pathway or parser necessity for real text.
> Original results and hashes remain frozen; corrected interpretation:
> `../swan_reframing1/composition_diagnostic_erratum.md`.

| Condition | Precision | Recall | F1 |
|---|---:|---:|---:|
| original | 0.8229 | 0.8571 | 0.8197 |
| composition | 0.3182 | 0.7341 | 0.4488 |
| reparse | 0.3921 | 0.7503 | 0.5157 |

- Composition precision change, median: **-0.5048** (p=9.31323e-10).
- Precision change minus recall change, median: **-0.3890** (p=9.31323e-10).
- Historical decision string: `precision_normalization_dilution_supported`;
  current interpretation is limited to the artificial D scorer diagnostic.
- No API, parser, generation, injection, or attack call was run.
