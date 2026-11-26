# DeepSeek SWAN preflight readiness

The independent pre-execution audit passed.

- Model: `deepseek-flash` (DeepSeek-V4.1-Flash)
- Scope: 5 frozen sources, first slot only
- Maximum calls: 1 probe + 50 generations = 51
- Conservative peak/all-cache-miss bound:
  $0.056698
- Proposed authorization: $0.08 and
  51 calls
- Active authorization: absent
- DeepSeek, Bedrock, parser, S2Match, detector, and attack calls: 0

The local credential file is mode 600 and ignored by Git, but the preexisting
credential value was exposed in conversation and must be revoked and replaced.
The inactive template cannot authorize execution. A rotated credential and an
explicit approval of both limits are required before the single model probe.

This is pre-execution evidence only. DeepSeek is a non-equivalent substitute
for the official Claude generation backend.
