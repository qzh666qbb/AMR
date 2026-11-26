# Partial Run Final Disposition

Recorded: 2026-09-16

Status: transparently terminated as an incomplete feasibility run.

## Saved State

- Frozen allocations: 250 watermarked sources, 250 calibration controls, and
  250 independent test controls.
- Complete baseline documents: 66.
- Complete slot checkpoints: 558.
- Accepted target slots: 27.
- Accepted slots per complete document: 48 with zero, 12 with one, 5 with two,
  and 1 with three.
- Mechanically eligible complete documents: 0.
- API records: 5,510 complete, 0 in flight, 0 failed or uncertain.
- No quality review, attack condition, mechanism test, or final analysis was
  run.

## Interpretation

The protocol requires all fixed allocations to reach Gate A. Because execution
stopped after a partial baseline run, Gate A was not evaluated. The saved state
is neither a successful final experiment nor a formal negative result.

The checkpoint distribution is visible and therefore cannot be used to tune
this protocol while preserving its confirmatory status. Reaching Gate A would
require at least 104 of the remaining 184 allocations (56.5%) to become
eligible after none of the first 66 complete allocations met even the
five-accepted-slot prerequisite.

The selected disposition is termination, not continuation. This is a
resource and feasibility decision, not a preregistered futility test and not a
Gate A outcome. No attack condition, quality review, calibration, mechanism
test, or final analysis was run. Any future normal-length study must have a
separate rationale and preregistration and may not be presented as a tuned or
completed version of this run.

The claim-level rationale is recorded in
`../../CLAIM_EVIDENCE_MATRIX.md`.
