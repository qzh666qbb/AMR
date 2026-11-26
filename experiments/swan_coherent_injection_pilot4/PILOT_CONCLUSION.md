# Coherent Injection Pilot 4 Conclusion

Status: **negative result; stopped before auxiliary review or detection.**

Pilot 4 tested a new concise event-log topic while retaining the fixed
target-47 injection. Its first slot exhausted all 20 attempts:

- 17 candidates passed the surface gate but had target S2Match at most
  `0.6666666666666667`;
- 3 candidates were longer than the frozen 18-word maximum and were rejected
  before parsing;
- 0 candidates were accepted and 0 were retained as fallback;
- 0 parser/scorer warnings, stderr diagnostics, or exceptions were observed;
- 21 provider calls completed including the model-identity probe;
- 0 calls were uncertain or invalid;
- peak-price accounting was USD 0.0035673.

The fixed phrase `Seattle transport report` introduced enough additional
candidate structure to miss target 47. This negative result does not alter
Pilot 2's valid 10/10 strict-injection evidence. No auxiliary review or
detection ran.

Manifest SHA256:
`bf24d4a304500594012acb25f8a8838ee25bba1e55a0956ea1966b05cc17d081`

Result SHA256:
`93bf967c20b4fb73fe5b425d50748ed23d9480ecbcfa04bf12b9c3e3e19e8ad8`
