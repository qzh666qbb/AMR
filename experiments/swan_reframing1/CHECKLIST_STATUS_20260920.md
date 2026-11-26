# Checklist Status 2026-09-20

Source: `任务清单.md`

| Status | Count |
| --- | ---: |
| Completed | 151 |
| Uncompleted | 85 |
| Total | 236 |

## Uncompleted items

The 85 unchecked items are not an active execution queue.

| Class | Count | Sections | Reason |
| --- | ---: | --- | --- |
| Blocked downstream confirmation | 71 | 0.3, 5.3, 5.4, P6, P7, P8, P13 | Both normal-length generation routes entered Branch C before a qualifying cohort existed. Quality, transformation, calibration, detection, and mechanism endpoints therefore cannot be completed. |
| Conditional or intentionally inactive | 14 | 5.2, P9, P11, P15 | These items require a new experiment, an active strong specificity claim, a new cohort, main authorization, or the actual pre-submission literature refresh. Their trigger conditions are absent. |

The newly completed P13 item is the no-parser/no-S2Match reconstruction of the
source-anchored stopping conclusion. Its evidence is
`experiments/swan_source_anchored1/pilot_closure/`.

No unchecked item authorizes:

- another paid generation route;
- access to a sealed main cohort;
- model-assisted labels presented as human review;
- transformation or detection on the failed Pilot cohort;
- post-hoc changes to prompts, thresholds, budgets, or inclusion rules.

The unresolved parser-warning stop remains recorded in
`experiments/swan_source_anchored1/pilot_closure/audit.json`.

The legacy reframing audit's single unexpected literature-report change is
reconciled by `audit_v2.json`. The legacy allowlist remains unchanged and its
`ok=false` is retained; v2 proves the exact SUPERSEDED notice insertion and
reuses the 82-original and CL01--CL16 checks. This does not change the
151/236 checkbox count.
