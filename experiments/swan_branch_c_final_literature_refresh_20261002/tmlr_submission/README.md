# TMLR Submission Draft

Status: anonymous unified draft, editorially revised on 2026-10-26 using
unchanged frozen evidence; not externally submitted.

The manuscript independently re-evaluates how the segmentation conditions
of existing sentence-level watermarks affect detection and guarantee
coverage. It combines the SWAN interface audit and SemStamp/SimMark exact
worst-case evaluation in one draft. The
evidence streams share a research question but do not substitute for one
another's system-specific endpoints. In particular, the draft reports no
final real certified rate.

## Editorial Revision

The first 2026-10-25 revision attributes the known segmentation risk, original
z-statistic, elementary unit-count ceiling, and existing alignment DP to
their sources. It adds a SWAN--AliMark--exact-evaluation comparison of search
objects, DP states, objective functions, and guarantee scopes. Contributions
are limited to the bounded case study, declared exact-evaluation contract,
and audited implementation record.

The subsequent scope revision centers the title, abstract, research
questions, and discussion on segmentation factors and guarantee boundaries.
It adds factor/evidence and transformation/coverage tables and states the
conditional effective region of a completed exact evaluation. It does not
establish a multi-policy mild-attack stability region or a universal failure
theorem for strong rewriting. The SWAN--AliMark objective comparison remains.

The 2026-10-26 revision organizes the contributions as controlled
independent re-evaluation, complete worst-case evaluation, and audited
detector validity and certification feasibility. The revised abstract
reports the observed SWAN behavior, exact oracle checks, healthy SemStamp
baseline, and certification stop. It does not infer that a failure outside
an original evaluation's scope contradicts the original reported results.
The Chinese and English writing package is
[第一篇_核心贡献与摘要.md](../../../第一篇_核心贡献与摘要.md).

See [EDITORIAL_REVISION.md](EDITORIAL_REVISION.md) for the concrete changes.
The previous manuscript, PDF, build record, bibliography, and README are
preserved under
`report_assets/manuscript_revision_20261025/before/` at the workspace root.
The immediately preceding 16-page revision, including its editorial note
and manifests, is separately preserved under
`report_assets/manuscript_scope_revision_20261025/before/`.
Experimental claims, endpoints, and historical submission decisions are
unchanged.

## Build

From this directory:

```bash
tectonic main.tex
```

Expected output: `main.pdf`.

For an isolated build, copy `main.tex`, `references.bib`, `tmlr.sty`,
`tmlr.bst`, and `fancyhdr.sty` to a temporary directory, compile there, and
copy only the resulting PDF back. The current `BUILD.json` records the
verified isolated build.

The parent `MANIFEST.sha256` is a historical evidence snapshot, including
the pre-revision manuscript hashes. It is not a manifest for the revised
PDF. Current editorial files are indexed by `EDITORIAL_MANIFEST.sha256`;
the current revision audit is under
`report_assets/first_paper_reframing_20261026/`. The
`report_assets/manuscript_scope_revision_20261025/` and earlier
`report_assets/manuscript_revision_20261025/` archive remains unchanged.

## Template Provenance

- Official source:
  `https://github.com/JmlrOrg/tmlr-style-file`
- Frozen HEAD:
  `7bf90efe3a0debbba703c05c43f3ff7e4d4a2992`
- Downloaded archive SHA256:
  `48f9f972cc812d2cfc8032a78578c2f5d8939b92fbd4f61095e8cbeb3394f92d`
- Included upstream files:
  `tmlr.sty`, `tmlr.bst`, `fancyhdr.sty`, `LICENSE`

The upstream style files are unmodified.

## Submission Boundary

Before external submission:

1. confirm authorship, affiliations, conflicts, funding and ethics fields;
2. review every sentence and citation manually;
3. prepare an anonymous redistributable artifact without sealed text,
   credentials or restricted third-party payloads;
4. replace the placeholder OpenReview URL only after a submission exists.

No new experiment is authorized by this draft.
