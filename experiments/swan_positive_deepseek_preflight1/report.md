# DeepSeek SWAN backend preflight

The independent execution audit passed.

- Backend: `deepseek-flash` (DeepSeek-V4.1-Flash)
- Frozen sources and slots: 5 first slots
- Probe calls: 1
- Generation calls: 41
- Total calls: 42
- Conservative peak-price cost: $0.006236
- Approved ceiling: $0.08
- Accepted slots: 1/5
- Continue gate: at least 3/5
- Decision: `stop_deepseek_route`

Per-source result:

- `pilot-000`: attempts=10, max=0.4242, accepted=False
- `pilot-001`: attempts=1, max=0.7500, accepted=True
- `pilot-002`: attempts=10, max=0.4286, accepted=False
- `pilot-003`: attempts=10, max=0.6007, accepted=False
- `pilot-004`: attempts=10, max=0.6667, accepted=False

Across 41 generated candidates, the maximum S2Match score was
0.7500, the mean was 0.3378, and exactly one
candidate reached 0.75. Four rejected slots are explicit fallbacks.

This is backend-feasibility evidence only. It is not an official Claude
reproduction, not a complete SWAN positive set, and contains no detector or
attack result. The frozen DeepSeek route must not be extended or retuned on
these observed sources.
