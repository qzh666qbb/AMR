# Normal-Length Boundary-Location Pilot Conclusion

Status: **completed exploratory location comparison; standard C2 construction
failed; no detection evasion**.

Date: 2026-09-21

## Frozen Input

The source is the frozen 126-word, twenty-unit document from
`swan_normal_length_coherent_baseline1`. Its baseline is 20/20 green with
`z=7.745966692414833`.

Detector-blind syntax rules found four natural merge boundaries and zero
natural internal split points. The standard all-period `C0 -> C2` intervention
therefore cannot be constructed without cutting a simple sentence. This is
recorded as `no_eligible_internal_split`, not repaired after detection.

The frozen hash selector chose nonadjacent source boundaries 4 and 0:

- `R0` merges source units 4 and 5;
- `R1` restores that boundary and merges source units 0 and 1.

Both conditions contain exactly nineteen Punkt units, the same case-sensitive
word sequence and order, the same character count, and the same punctuation
multiset. `R0 -> R1` is exactly one split plus one merge at constant `N=19`.

## Quality Screen

Two detector-blind model-assisted reviews both passed. Each marked meaning and
event roles preserved, found no severe problem, and scored both texts 4/5 for
naturalness. This does not count as the formal two-human blind review.

## Detection Result

| Condition | N | Green | Green rate | z | `z > 2.33` |
|---|---:|---:|---:|---:|---|
| C0 | 20 | 20 | 1.0000 | 7.74597 | yes |
| R0 | 19 | 19 | 1.0000 | 7.54983 | yes |
| R1 | 19 | 18 | 0.9474 | 7.02002 | yes |
| R4 | 20 | 20 | 1.0000 | 7.74597 | yes |

Moving the merged boundary from `R0` to `R1`, at fixed `N`, changed:

- green count by `-1`;
- green rate by `-0.0526316`;
- z by `-0.5298129`;
- the theoretical 1% decision by `detected -> detected`.

The changed evidence is localized to the newly merged unit:

- `R0` merged unit: maximum Bank50 score `0.6666667` at template 43,
  target-47 score `0.4571429`, green;
- `R1` merged unit: maximum Bank50 score `0.6000000` at template 43,
  target-47 score `0.4324324`, not green.

All other units reuse their frozen source vectors exactly. The cached and
official S2Match entry points agreed to `1e-12`, and all parser diagnostics
were empty. Exact restoration recovered C0 byte for byte and recovered its
20/20 result.

## Audit And Cost

The offline audit passed every invariant and independently recomputed all
score-vector maxima, green labels, document statistics, source reuse, and the
paired difference. It made zero parser, S2Match, detector, or provider calls.

The quality screen made two determined provider calls. Peak-price cost was
USD 0.000345, with zero uncertain or invalid calls. No new text-generation
call was made.

Key SHA-256 values:

- manifest:
  `e01692a212166bbaf116ca8799c517c0226b0548c1bfa4b3df2b223afe1e934e`
- inputs:
  `ec3344b28a8ff8c1435be674b6f0eb11ed12f482ab5733bc51fe6cedf7a73945`
- quality:
  `b762c3b119062d6fc833e4f408300ca82747701a89b9738096274b0d2a905e72`
- equivalence:
  `b42caf24d04d694a0f900865bf09a56d60642254e58d14cc046dabd94e0735ff`
- detection:
  `e440addd9f2487ff9d3e44400e7a6866fe8f13bf9154b7adf6ddbe0fb3d92806`

## Interpretation

Allowed conclusion:

> In one targeted synthetic document, relocating one natural merged boundary
> changed one unit's real candidate-template match and reduced aggregate SWAN
> evidence while detector-unit count, words, word order, and punctuation
> multiset remained fixed.

Not allowed:

- the standard `C0 -> C2` effect was established;
- the watermark was removed or the detector was evaded;
- a population attack rate or statistical effect was estimated;
- equal FPR across conditions was established;
- normal natural prose or source-anchored text was validated;
- independent human quality review was completed.

The next paper-grade experiment requires fresh source-anchored prose that
contains a preregistered natural internal split, two independent human
reviewers, and independent condition-specific FPR calibration. The present
document must not be boundary-tuned after observing this result.
