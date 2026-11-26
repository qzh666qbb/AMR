# SemStamp Certified Defense v3 - Compiled Core Scale 2 Protocol

Version: v1.0
Date: 2026-10-08
Stage: v3 WP2 deterministic amplified maximum-scale validation
Status: Frozen before amplified topology execution

## 1. Reason for a Separate Protocol

Compiled Core 1 passed its four-platform correctness matrix but its frozen
maximum-scale selector stopped: none of the seven real `plan_index=800`
target edge counts had a pair count strictly above the historical fixed-`N`
value `83,540,900`.

That stopped attempt remains immutable at:

```text
V3_COMPILED_CORE1_MAXIMUM_SCALE_SELECTION_STOP
```

Scale 2 does not alter that result. It creates a deterministic synthetic
stress topology solely to validate the unchanged compiled core above the
historical scale.

## 2. Frozen Inputs

Scale 2 reuses without modification:

- v3 core source SHA256:
  `3a303cf0ff6c3ed37fcb8969524dd080da32ec5181d9f7d0422b877a2523edd2`;
- Linux binary SHA256:
  `ee447f845ceef5cf155222e93bfb741996efba73194f0b4035b2716759a7c7b6`;
- Compiled Core 1 protocol SHA256:
  `07243923d41981b86a3c2412e1bddf48a4c7357a5cb8d023dcaac80c2da8ec7f`;
- shared correctness observation SHA256:
  `7390f0e621279891703f287c7faf1d9aa428e9b53546c04f55be1dd15f3fde68`;
- v2 renderer rows SHA256:
  `8625f6b074150d4ec099b9e57da00d6b08167b42f25ad95d34b975682e5a7474`.

All four correctness replay artifacts must pass SHA and semantic checks before
scale execution.

## 3. Deterministic Amplification

The source identity remains the refined topology at `plan_index=800`:

- source atom count $n=5,554$;
- source edge count $m=173$;
- radius $b=3$;
- raw text SHA256
  `bcd44daf7325ffafccb45f6cb6d3d5dcc91012724800d65980054a175d588d68`.

The amplified synthetic topology is frozen as:

$$
n'=6,500,\qquad
B'_0=\left\{\left\lfloor\frac{6,500b}{5,554}\right\rfloor:
b\in B_0\right\}.
$$

The runner must verify that $B'_0$ contains exactly 173 strictly increasing
internal boundaries. It solves target edge count `173`, radius `3`, and
all-allowed span legality. No raw text is transformed, emitted, tokenized, or
scored.

The choice `6,500` is frozen before any amplified core output is observed.
It is not selected from a post hoc sweep; Scale 2 has exactly one amplified
atom count and one target edge count.

## 4. Required Runs

Each of two fresh Linux replays performs:

1. all seven real target edge counts `170..176` in score-blind mode, for
   identity and Core 1 Stop reconstruction;
2. one amplified all-allowed score-blind topology run;
3. one amplified synthetic mode-5 sidecar dump;
4. one amplified mode-5 score run.

The two replay outputs must independently satisfy all gates and their
amplified score-blind stdout, sidecar SHA256, and mode-5 stdout SHA256 must be
byte-identical.

## 5. Gates

All gates are mandatory:

1. four prior correctness artifacts are Pass and share the frozen observation
   SHA;
2. real target `173` reproduces `769,113` spans and `83,540,900` pairs;
3. no real target satisfies
   `83,540,900 < pairs <= 200,000,000`, reconstructing Core 1 Stop;
4. amplified unique pairs are strictly greater than `83,540,900` and at most
   `200,000,000`;
5. amplified unique spans are at most `2,000,000`;
6. sidecar dump stdout is byte-identical to amplified score-blind stdout;
7. mode-5 replay preserves all discrete topology fields;
8. peak child RSS upper bound is at most `16 GiB`;
9. every individual core call finishes within `3,600` seconds;
10. no model, CUDA, detector score, threshold, certificate cohort, generation,
    or network provider is accessed.

Passing Scale 2 closes v3 WP2 compiled-core validation and permits RTX 3090
feature-throughput measurement. It does not itself authorize WP5.

## 6. Outputs

```text
CONTRACT.json
MAXIMUM_SCALE_LINUX_REPLAY0.json
MAXIMUM_SCALE_LINUX_REPLAY1.json
AUDIT.json
CONCLUSION.md
SHA256SUMS
```

Machine-readable artifacts use canonical JSON and mode `0600`.
