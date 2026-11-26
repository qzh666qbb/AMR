# Local Qwen SWAN feasibility preflight

The independent offline audit passed.

- Backend: local Qwen2.5-0.5B-Instruct
- Frozen sources: 5
- Tested slots: first slot of each source
- Local generations: 50
- Parser calls: 50
- S2Match calls: 50
- Accepted slots: 0/5
- Continue gate: at least 3/5
- Decision: `stop_local_qwen_route`
- DeepSeek and Bedrock calls: 0

Per-source score summary:

- `pilot-000`: max=0.5911, mean=0.2643, accepted=False
- `pilot-001`: max=0.5263, mean=0.3574, accepted=False
- `pilot-002`: max=0.2857, mean=0.2220, accepted=False
- `pilot-003`: max=0.4092, mean=0.2883, accepted=False
- `pilot-004`: max=0.3959, mean=0.2505, accepted=False

Across all 50 candidates, the maximum S2Match score was
0.5911, the mean was 0.2765, and no candidate
reached 0.75. Every returned slot is explicitly marked as a rejected fallback.

This is backend-feasibility evidence only. It does not establish that local
generation is generally incapable of SWAN injection, does not evaluate
detector TPR, and produces no attack or ASR result. The frozen Qwen route must
not be extended or retuned on these observed sources.
