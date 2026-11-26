# SWAN length-gate tradeoff diagnostic

> 2026-09-18 terminology note: saved raw AMR is R(s); scored candidate graph
> is T(R(s)); the target belongs to fixed B. This is a retrospective candidate
> filtering/association diagnostic, separate from synthetic D experiments.
> Original scores, journals and manifest are unchanged.

Status: complete retrospective offline diagnostic.

## Integrity

All 605 saved candidate AMRs were rescored against their recorded target templates. 359/359 historical scores reproduced within absolute tolerance 1e-12; the maximum absolute F1 delta was 0.

The source inventory contains 606 attempt traces: 605 complete candidates and 1 uncertain trace with no candidate AMR.

The final materialization pass computed 605 unique candidate scores. Deterministic implementation reruns are documented in the protocol and are not additional samples. There were zero model, generation, neural-parser, network, detector, or attack calls.

## Candidate-level gate effect

| Quantity | Count |
|---|---:|
| Candidate attempts | 605 |
| Historical candidate-gate passes | 359 |
| Historical accepted attempts | 4 |
| Threshold passes after rescoring every candidate | 8 |
| Gate-rejected attempts | 246 |
| Gate-rejected candidates with F1 >= 0.75 | 4 |
| Observed slots with any threshold pass | 6 / 8 |
| Slot prefixes whose first threshold pass was gate-rejected | 2 |

The candidate and slot-prefix rows are direct filtering quantities at their respective levels. Of the 359 gate-eligible candidates, 355 still failed S2Match. Of the 246 gate-rejected candidates, 242 also fell below 0.75. The gate therefore contributed to the low yield but does not explain most candidate failures.

## Length and S2Match

| Length class | n | Gate pass | F1 >= .75 | Median candidate triples | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| <7 | 101 | 0 | 3 | 14.0 | 0.3750 | 0.6667 | 0.4545 |
| 7-12 | 359 | 359 | 4 | 19.0 | 0.3636 | 0.6667 | 0.4762 |
| >12 | 145 | 0 | 1 | 29.0 | 0.2804 | 0.6471 | 0.3889 |

Descriptive Spearman correlations over all attempts:

- word count vs candidate triples: `0.5607`
- word count vs precision / recall / F1: `-0.2718` / `-0.0459` / `-0.2644`
- candidate-minus-target triples vs precision / recall / F1: `-0.6722` / `0.1053` / `-0.5250`

Across 32 templates observed in both the 7-12 and >12 groups, the median within-template 7-12 minus >12 contrast was `0.1127` for precision, `0.0000` for recall, and `0.1198` for F1.

The >12-word group has a median of 29 candidate triples versus 19 in the 7-12 group. Its median precision is lower by 0.0833, while median recall is lower by only 0.0196. Together with the graph-excess correlations, this is consistent with whole-candidate-graph precision dilution.

## Interpretation boundary

Decision: `gate_directly_removed_observed_threshold_candidates`.

This diagnostic can measure the gate's direct filtering of already observed candidates and whether graph-size changes co-occur with precision dilution. It cannot establish that the appended prompt caused those patterns, compare DeepSeek with Claude, show that the model is irrelevant, or estimate an ungated document completion rate. Accepting an earlier rejected candidate would have changed later adaptive attempts and slots. The reported correlations and medians are descriptive.

`swan_positive_deepseek_length_confirmation3` was not executed.
