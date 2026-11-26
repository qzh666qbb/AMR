# Normal-Length Coherent Pilot 1 Conclusion

Status: **20/20 strict injection and model-assisted quality gate passed.**

The frozen run produced one 126-word, twenty-unit project event log:

- 20/20 unique strict acceptances;
- accepted target S2Match range `0.75--0.9501601412241358`;
- 26 rejected candidates retained in the immutable trace;
- 0 fallback slots;
- 0 parser/scorer warnings, stderr diagnostics, or exceptions;
- both detector-blind event-log reviews passed with scores `4/4/4/5`;
- 49 complete provider calls, 0 uncertain/invalid calls;
- USD 0.0084804 at peak-price accounting.

The document preserves every selected sentence and its order exactly. It
meets the frozen 100--180-word engineering length gate but uses the same
favorably selected target 47 for every slot.

The quality checks are same-backend model-assisted reviews, not two
independent human reviewers. The document is not source-anchored and does not
establish empirical FPR. Therefore this result permits only the separately
frozen local baseline detection and does not authorize a boundary attack.

Manifest SHA256:
`bd02fce51992f9f7fcecf4586505de26ce1c030eca9c97345fb61bee1624cb3f`

Result SHA256:
`d71fe9a9946c1c4feff85ef49122267b5a1f1c724294c1b35b1a45b30d042587`
