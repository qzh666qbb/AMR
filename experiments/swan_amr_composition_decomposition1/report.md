# SWAN synthetic scorer diagnostic (corrected interpretation)

> 2026-09-18 ERRATUM: evidence_class=`synthetic_scorer_diagnostic`.
> Original constituents are real T(R(s)); deterministic composition is
> artificial D followed by T; merged-text reparse is real T(R(merged text)).
> D is neither a natural-text parser output nor gold AMR. This comparison
> cannot establish parser necessity or the main cause of the real attack.
> Original summary, scores, decision strings and manifest remain unchanged.
> See `../swan_reframing1/composition_diagnostic_erratum.md`; the pre-edit
> report is preserved under `../swan_reframing1/originals/experiments/`.

| Condition | Accepted target median | Target green | Bank green units |
|---|---:|---:|---:|
| Original constituents | 0.8197 | 108/108 | 117/120 |
| Deterministic composition | 0.4502 | 0/108 | 11/60 |
| Merged-text reparse | 0.5200 | 8/108 | 14/60 |

- Composition minus original median document difference: **-0.3889** (one-sided sign p=9.31323e-10).
- Reparse minus composition median document difference: **0.0599** (one-sided sign p=0.99997).
- Historical decision string: `composition_dilution_only`; current scope is
  scorer sensitivity to this artificial graph enlargement, not real-text causality.
- No API, parser, generation, injection, or attack call was run.
