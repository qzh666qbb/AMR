# Length-confirmation2 pilot operational stop report

Stop date: 2026-09-18

## Decision

The pilot is stopped under its frozen uncertain-call rule. DeepSeek call
`dslength2-pilot-003-slot-00-attempt-82` was journaled before transport but
ended in `ReadTimeout`. The request may have reached the provider, while no
complete valid response was available locally. It is therefore not replayed,
deleted, repaired, or counted as a model rejection.

The pilot is operationally incomplete, not a failed five-document structural
gate. Three allocated documents are terminal injection failures, the fourth
is censored by the uncertain call, and the fifth was not started. Main remains
unauthorized. No detector, attack, or downstream count-neutral stage ran.

## Resource evidence

```text
DeepSeek journals:                 607
complete journals:                 606
failed_or_uncertain journals:        1
model probe calls:                    1
generation call records:            606
generation attempt traces:          606
complete candidate traces:          605
uncertain traces without candidate:   1
prompt tokens in complete calls: 312462
cached prompt tokens:            194367
completion tokens:                8962
complete-call peak-price cost: $0.1044930
uncertain-call full reserve:    $0.0010518
authorization accounting:      $0.1055448
```

The authorization accounting conservatively charges the uncertain request at
its full prerequest reserve. It is below the frozen pilot ceiling of 10,241
calls and USD 18.19.

## Candidate and injection evidence

```text
complete candidates:       605
candidate-gate passes:     359
S2Match evaluations:       359
accepted slots:              4
16/16 documents:             0
structurally eligible:       0
```

The 7--12-word, single-sentence candidate rule was therefore operational and
passed 59.34% of complete candidates. The uncertain final request has no
response or candidate AMR and is not counted as a candidate or assigned a
zero score. Passing the gate did not guarantee template acceptance.

| Allocation | Complete candidates | Gate pass | Historical evaluated max | Accepted slots | State |
|---|---:|---:|---:|---:|---|
| `dslength2-pilot-000` | 267 | 174 | 0.756757 | 4 | failed at slot 4 after 128 attempts |
| `dslength2-pilot-001` | 128 | 74 | 0.748464 | 0 | failed at slot 0 after 128 attempts |
| `dslength2-pilot-002` | 128 | 52 | 0.604651 | 0 | failed at slot 0 after 128 attempts |
| `dslength2-pilot-003` | 82 | 59 | 0.692308 | 0 | censored by the 83rd request at slot 0 |
| `dslength2-pilot-004` | 0 | 0 | not observed | 0 | not started |

Exhausted fallbacks were recorded but never accepted. In particular,
Among candidates evaluated during the frozen run, `dslength2-pilot-001`
reached 0.748464 but remained below the preregistered 0.75 threshold.

## Retrospective offline gate diagnostic

After this run was closed, a separately recorded retrospective diagnostic
rescored all 605 available candidate AMRs, including the 246 candidates that
the length/structure gate had rejected before S2Match. All 359 historical
scores reproduced exactly. Four rejected candidates reached S2Match >=0.75;
they occurred in two observed slot prefixes, whose first threshold passes
were both six-word candidates. The other 242 gate-rejected candidates and
355/359 gate-eligible candidates remained below threshold.

Longer candidates showed the expected whole-graph normalization pattern:
the >12-word group had median candidate graph size 29 triples, precision
0.2804, recall 0.6471, and F1 0.3889, versus 19 triples, precision 0.3636,
recall 0.6667, and F1 0.4762 in the 7--12-word group. Candidate-minus-target
graph size correlated more strongly with precision (`rho=-0.6722`) than
recall (`rho=0.1053`).

This establishes that the strict slot-length gate discarded some observed
high-S2Match candidates and that overlong graph expansion co-occurred with
precision dilution. It does not identify a causal prompt effect, compare
models, or reconstruct an ungated document completion rate because accepting
an earlier candidate would change the later adaptive path. See
`../swan_length_gate_tradeoff1/report.md`.

## Claim boundary

This run shows that the new length instruction materially increased
candidate-level compliance, but it does not estimate the complete pilot gate
because two allocated documents lack terminal generation outcomes. It
provides no evidence for detector TPR, attack success, or count-neutral
boundary effects.

Any continuation must use a new experiment name, a new complete history
snapshot, wholly unseen sources, a newly frozen budget, and a prospective
rule for handling uncertain calls. The shard-11 calls and outputs cannot be
reused as confirmation data.
