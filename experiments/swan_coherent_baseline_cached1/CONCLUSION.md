# Coherent Baseline Conclusion

Status: **exploratory coherent baseline established; no attack authorized.**

## Result

The immutable 53-word document contains ten exact sentence units. Every source
slot is a genuine no-fallback SWAN acceptance with target S2Match at least
0.75. A separate detector-blind event-log adjudication passed its frozen
2-of-3 model-review rule.

Full Bank50 detection produced:

- `N = 10`;
- `green = 10`;
- green rate `1.0`;
- `z = 5.477225575051661`;
- detected at the theoretical 1% threshold (`z > 2.33`);
- detected at the theoretical 5% threshold (`z > 1.645`);
- zero parser/scorer diagnostics;
- zero provider calls during detection.

The cached scorer matched the official string entry point exactly on all
three preregistered equivalence pairs: every precision, recall, and F1
absolute difference was `0.0`.

Across coherent Pilots 1--4 and the three-call adjudication, 158 provider
calls completed with zero uncertain/invalid calls. Peak-price accounting was
USD 0.0267408.

## Evidence Boundaries

This is a targeted target-47 engineering construction, not an estimate of
Bank50-wide generation success. The quality gate is a disclosed post-hoc
genre adjudication with two of three same-backend model reviews passing; it is
not independent human review. The document is 53 words, so it does not satisfy
the project's 100--220-word normal-length gate. Independent empirical FPR
calibration remains pending.

Accordingly, this result establishes a usable exploratory ten-sentence
detector-positive baseline, but it does not satisfy Gate A/B for the formal
normal-length main experiment and does not authorize a boundary attack.

## Frozen Hashes

- manifest:
  `d53901a816130030971de72d043641fbb10d4fe5cd81b6a8317ea83e95ad7b90`
- inputs:
  `4c66985e2a00d12e40393ddafda74cac286cf074959e9534d3f736f76f974604`
- strict source result:
  `b7d699f39b8521c1a16f7afe181b7881a6cfa0a88b25cbf0f420c14a1d41bde0`
- quality result:
  `2a7a7b0bc31a8d875c6e7ae2cc44b2ccfd17d135310d3d3c0a0b9291ba082a99`
- equivalence check:
  `91de84520053b2f2c6c78d94270c1f37a8c560cd6bd8c9ba014b7e838b98e126`
- detection:
  `4558086b71dbd7f421278df896ddf40007ab94abce174aca1d7692ec2abdbadc`
