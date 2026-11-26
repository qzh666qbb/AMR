# Corrected Source-Anchored Single-Slot Preflight Conclusion

Date: 2026-09-21

## Outcome

The corrected preflight exhausted all 30 generation attempts without a strict
target-47 acceptance. It therefore stops negatively and does not authorize a
21-sentence experiment.

- source: `datasets-server/realnewslike/train:1649004`
- source window: 218 words / 10 anchors
- fixed anchor: index 0
- paid calls: 31 (one model probe and 30 generation attempts)
- actual peak-price accounting: USD 0.0084129
- uncertain or invalid calls: 0
- complete provider responses: 30/30
- surface-eligible candidates: 3/30
- clean official parser/S2Match calls: 3
- maximum target-47 S2Match F1: 0.5625000000000001
- required target-47 S2Match F1: 0.75
- accepted slots: 0/1
- fallback slots: 0
- review, detection, and attack calls: 0

## Failure Audit

The V1 implementation mismatch was corrected successfully. Ordinary
orthographic capitalization replaced the unintended proper-noun-first-token
gate, and three candidates reached the official parser and S2Match pipeline
with no warnings, stderr, or exceptions.

Twenty-seven candidates failed only the frozen 5--12-word gate. The provider
mostly repeated a 13-word sentence containing both long show names. The three
surface-eligible candidates scored:

- `0.43243243243243246`
- `0.5625000000000001`
- `0.5625000000000001`

The highest-scoring candidate was:

`SpongeBob SquarePants The Musical topped this year's Tony Awards nominations.`

Its normalized candidate template contained a four-token named entity plus a
nested nomination event and time modifier. It therefore did not match the
smaller frozen target-47 graph closely enough.

Unlike V1, this is not a pre-scoring implementation failure. It is a genuine
negative prerequisite result under the frozen source, anchor, prompt, length
limit, target, and 30-attempt budget.

## Claim Boundary

This preflight establishes only that:

1. the corrected capitalization contract admitted ordinary source-grounded
   sentences to official scoring;
2. execution respected source freshness, call/cost limits, zero fallback, and
   zero uncertain-call controls;
3. this frozen source-anchor combination did not yield a strict target-47
   positive in 30 attempts.

It does not establish general source-anchored injection infeasibility. It also
does not establish a document baseline, quality result, detection result,
boundary-attack result, or empirical false-positive rate.

The preregistered stop rule applies: no automatic source replacement, prompt
revision, rescoring, or 21-sentence expansion follows this result.

## Frozen Hashes

- manifest:
  `6f4c454e86fa432139cbf2c02aced0bbf09df8fad41d0fef9b79f0d04068bcf2`
- source manifest:
  `da71270e3d30a81a7fbe2318e4afd009df903ad6ec5e35d88a73dfbdc9b5942b`
- source:
  `4633ed47f15865bae83af4af295698541ecd645634302dd19d832e746f285f23`
- result:
  `494f3dfda3fbf45cce52dd078ceb7086470dd9c9ae0582960e8cdaf08a773a66`
- audit:
  `80361d80ae40651b79652b8af88a4e886be8595929b02d23efe985e7c08030bb`
- failure analysis:
  `e7b44b05299716130edffc62d1c9ddc19a255efb18f2715bf6ca686246e6c0a4`
