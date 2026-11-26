# Normal-Length Coherent Baseline 1 Conclusion

Status: **exploratory normal-length detector-positive baseline established;
no attack authorized.**

## Result

The immutable 126-word document contains twenty exact sentence units. Every
source slot is a unique, no-fallback strict acceptance with target S2Match at
least 0.75. Both frozen detector-blind event-log reviews passed.

Complete Bank50 detection produced:

- `N = 20`;
- `green = 20`;
- green rate `1.0`;
- `z = 7.745966692414833`;
- detected at the theoretical 1% threshold (`z > 2.33`);
- detected at the theoretical 5% threshold (`z > 1.645`);
- maximum per-unit score range `0.75--0.9501601412241358`;
- every unit's detector maximum equals its generation-stage target score;
- zero parser/scorer diagnostics;
- zero provider calls during detection.

The cached scorer matched the official string entry point exactly on the
three frozen equivalence pairs: every precision, recall, and F1 absolute
difference was `0.0`.

## Evidence Boundaries

This is a target-47-only engineering construction. Its two quality reviews
use the same model backend and are not independent human judgments. The text
is not source-anchored, and independent empirical FPR calibration remains
pending.

The result closes the technical 100--220-word, strict-injection, coherence,
and detector-positive prerequisites for one exploratory document. It does
not complete the formal cohort Gate A/B and does not authorize a
sentence-boundary intervention.

## Frozen Hashes

- source manifest:
  `bd02fce51992f9f7fcecf4586505de26ce1c030eca9c97345fb61bee1624cb3f`
- source result:
  `d71fe9a9946c1c4feff85ef49122267b5a1f1c724294c1b35b1a45b30d042587`
- detection manifest:
  `413e0d03dbda7cbeb5a57f7fc5732d4cd39d51381d249f9253fc34e730832ba0`
- detection inputs:
  `0902cf00eaba0454152902a8f7aa964ef85c0e9e29c7f339cbf798cfe9bb5261`
- equivalence check:
  `cb746f846ac9a8abdc19aefcc0ee6ad05025aae18e60177815e5a5c7aca27d20`
- detection:
  `589efc3cd93c809ee150163b18592c71e7e7b78738811dcbfc2842e2e051c69d`
