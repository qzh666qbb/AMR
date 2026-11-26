# SWAN Normal-Length Boundary Location Pilot 1

Date: 2026-09-21

## Purpose And Scope

Run an exploratory count-neutral boundary-location comparison on the frozen
126-word, twenty-unit SWAN-positive document.

The standard `C2` construction requires one natural internal clause split and
one non-overlapping merge so that the all-period baseline remains at `N=20`.
The frozen document has four conservative natural merge boundaries but zero
eligible internal split points. Standard `C2` is therefore a construction
failure and is not fabricated by cutting a simple sentence.

The permitted auxiliary comparison relocates one merged boundary:

- `C0`: exact all-period source, `N=20`;
- `R0`: one fixed period changed to a semicolon, `N=19`;
- `R1`: restore the `R0` period and change one different, nonadjacent period
  to a semicolon, `N=19`;
- `R4`: exact restoration of `C0`.

`R0 -> R1` is exactly one split and one merge at constant `N`. It is an
exploratory boundary-location control, not the preregistered standard
`C0 -> C2` main effect.

## Detector-Blind Construction

Use the frozen `FrozenSyntax` rules. A merge boundary is eligible only when:

- both adjacent units end/start in the supported period form;
- both are finite clauses with explicit subjects;
- both share a non-stopword content lemma or the right clause has a frozen
  pronoun link;
- replacing the left period with a semicolon makes Punkt recover one unit.

Enumerate all pairs of eligible boundary indices more than one position
apart. Select exactly one pair and orientation with
`SHA256("swan-normal-length-boundary-location1:" + document_sha256)`.
No AMR, Bank50 score, green label, or z value enters construction.

Both `R0` and `R1` must preserve:

- the exact case-sensitive word-token sequence and order;
- character length;
- punctuation-character multiset;
- exactly nineteen Punkt units;
- exactly one period-to-semicolon substitution.

`R4` must equal `C0` byte for byte.

## Detector-Blind Quality Screen

Before attack detection, run two blind model-assisted pair reviews. Left/right
order is frozen by document hash, condition names and detector data are
hidden, and reviewers receive only the two texts.

Both reviews must return valid JSON, set `meaning_preserved=true`,
`same_events_and_roles=true`, `severe_problem=false`, and score each text's
naturalness at least 3/5. These calls do not replace the formal two-human
blind review requirement.

## Detection

Reuse the frozen Bank50 score vectors for unchanged source units. Reparse and
score only the newly merged unit in each of `R0` and `R1`, using the
equivalence-checked cached S2Match implementation. Before scoring, compare
cached and official entry points on one fixed merged-unit/bank pair; all
precision, recall, and F1 differences must be at most `1e-12`.

Use green threshold 0.65 and null rate 0.25. Report `N`, green count, green
rate, z, and theoretical 1%/5% decisions for every condition. Report `R0-R1`
differences descriptively only. With one document, no population significance,
calibrated FPR, formal ASR, or general attack claim is permitted.

Any provenance mismatch, token/order/length/punctuation violation, review
failure, parser diagnostic, invalid score, or equivalence mismatch stops the
experiment.

## Budget

Only the two blind quality calls are paid. Their hard ceiling is two calls and
USD 0.0056496 at frozen peak prices. Detection makes zero provider calls.
This experiment does not authorize adaptive boundary selection or any further
text generation.
