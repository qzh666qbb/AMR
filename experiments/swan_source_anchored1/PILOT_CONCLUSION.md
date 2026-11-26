# Source-Anchored Pilot Conclusion

Status: **Branch C; stopped before quality review, transformation, detection,
and main.**

## Frozen result

The preregistered pilot completed all eight allocations. The journal records
1,891 terminal paid calls (one model probe and 1,890 generation calls), zero
uncertain or invalid calls, and peak-price accounting of USD 0.4919673.

Five documents completed all ten slots and passed every structural check.
Three documents terminated without source replacement after all 30 candidates
for a slot failed the detector-blind surface screen:

| Allocation | Detection units | Result |
| --- | ---: | --- |
| `anchor1-pilot-0000` | 6 | `no_surface_eligible_candidate` |
| `anchor1-pilot-0001` | 10 | structural pass |
| `anchor1-pilot-0002` | 10 | structural pass |
| `anchor1-pilot-0003` | 2 | `no_surface_eligible_candidate` |
| `anchor1-pilot-0004` | 10 | structural pass |
| `anchor1-pilot-0005` | 2 | `no_surface_eligible_candidate` |
| `anchor1-pilot-0006` | 10 | structural pass |
| `anchor1-pilot-0007` | 10 | structural pass |

The 60 completed slots each exhausted 30 attempts and used the frozen
highest-scoring surface-qualified fallback. No slot reached the
`S2Match >= 0.75` acceptance threshold. The three failed slots account for
the remaining 90 generation calls.

The evidence-derived pilot gate returned:

```json
{
  "allocated": 8,
  "structure_pass": 5,
  "passed": false,
  "reason": "Too few structurally eligible documents",
  "branch": "C"
}
```

Because the frozen structural gate requires at least 6/8 documents, baseline
quality review was not exported. Its absence is pending/not performed, not a
failed human judgment. No transforms, pair review, parser-based detector run,
attack endpoint, calibration/test control, or main authorization was created.

## Verification and stop state

Post-run `check` reproduced the frozen hashes and accounting:

- manifest SHA256:
  `3fa20cc2b23a6ed0d7faafd5929e1d378f15346b6966a8af10d60c8f92cb6427`;
- environment verified: `true`;
- paid calls recorded: 1,891;
- uncertain or invalid calls: 0.

During generation and replay, the frozen AMR dependency printed diagnostics
for `cause-01`, `more`, `ordinal-entity`, `name`, and `temporal-quantity`.
The runner did not promote these messages to exceptions, but `STOP_RULES.md`
independently classifies parser warnings as an experiment-level audit stop.
This reinforces the prohibition on main execution; it does not change the
already-failed 5/8 structural gate.

The route is closed under Branch C. The result is a source-anchored generation
feasibility failure under this protocol. It is not evidence that SWAN is
robust, and it does not estimate the count-neutral attack effect.
