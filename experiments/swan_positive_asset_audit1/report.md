# SWAN positive-asset availability audit

Date: 2026-09-16. Status: complete offline audit.

## Decision

No checked public or local asset meets the joint gate for a traceable SWAN
injection, an independent document, normal form, and detector-blind human
quality. The number of qualifying existing documents is
**0**.

This is a bounded absence statement. It applies to the public locations and
local candidate families frozen in `manifest.json`; it does not assert that no
public or private copy exists elsewhere.

## Public release audit

The fixed official snapshot is commit
`2ca0c2071c8d0c6bb3739b2b2bcfb34cfe63eb2a`. Its recursive tree contains
36 tracked files and
8 JSON data files, all of
which are AMR banks or AMR/template artifacts. It contains
0
pre-generated watermarked-text files. The checked repository has
0 releases and
0 tags.

The README treats C4 REALNEWS as prompts and human references, then directs
users to run the injector and create `output/watermarked` locally. The paper
links the code repository but no separate pre-generated watermarked-text
asset was found in the checked paper, GitHub, HuggingFace, or Zenodo locations.

## Local four-gate inventory

| Candidate family | Independent | Normal form | Injection evidence | Quality evidence | Joint |
|---|---:|---:|---|---|---:|
| Official public release | 0 | 0 | no released text | not applicable | 0 |
| Short three-arm baselines | 30 | 0/30 | 21/30 all five slots accepted; 29/30 detected | baseline blind-human quality not assessed | 0 |
| Sentence-growth prefixes | 1 document | 1/3 prefixes | 19/20 accepted in the only normal-form prefix | 0/3 automated pass; no blind-human labels | 0 |
| Generator comparison | 1 prompt | 0 watermarked arms | upstream 0/5; local 3/5 accepted | 0/3 automated pass; no blind-human labels | 0 |
| Grounded injection | 5 | 1/5 | 0/5 fully injected; 0/5 detected | 0/5 automated pass; no blind-human labels | 0 |
| Quality-first windows | 30 | 30/30 | injection not run | 14/30 automated pass; no blind-human labels | 0 |
| Oracle compositions | 0 | 6/6 containers | 137/150 component slots; 6/6 original detected | known repetitive cross-topic containers | 0 |
| Terminated final run | 66 complete | 56/66 | 0/66 reached five accepted slots | not assessed | 0 |
| Bank known-positive examples | 0 documents | 0/3 | parser/matcher examples, not generated documents | not assessed | 0 |

The closest length-and-quality asset is the 14 quality-first C4 windows, but
none was watermarked. The closest traceable watermarked asset is the short
30-document cohort, but every document is only 17--46 words. The six
normal-length oracle batches concatenate unrelated short documents and remain
mechanics diagnostics rather than independent natural documents. The
terminated final run is not reused: 56/66 complete baselines had normal form,
but 0/66 met its minimum injection prerequisite and no quality review ran.

## Frozen next collection

The new protocol allocates 5 pilot and 30 main sources from C4 train shard 8
or later, after a fresh global identity exclusion. All 35 identities are
frozen before generation, pilot and main are disjoint, and no replacement is
allowed.

It uses the exact public SWAN injection path with the repository's current
Claude Sonnet 4.5 default. This is explicitly not the retired Claude 3.5
Sonnet v2 used in the paper. A qualifying baseline must have 16/16 accepted
sentence slots, 100--220 words, exactly 16 detector-independent sentence
units, and two blind human quality passes. Original detector response is an
outcome, never a selection criterion.

Execution is **not authorized** because this fixed backend requires a paid
remote API. No generation, model, parser, S2Match, detector, or attack call was
made by this audit. Any future execution requires explicit budget
authorization plus a pre-execution identity/runtime hash manifest.

## Reproducibility

- Protocol: `protocol.md`
- Frozen evidence and exact URLs: `manifest.json`
- Machine-readable result: `summary.json`
- Independent offline check: `audit.json`
- Audit implementation: `../../scripts/audit_swan_positive_assets.py`
