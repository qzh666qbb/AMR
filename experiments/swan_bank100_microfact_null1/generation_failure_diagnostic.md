# Post-hoc microfact generation failure diagnostic

This analysis does not alter any frozen label.

- Strict JSON decoded: **7/30**.
- One-character missing-bracket diagnostic repairs: **23/30**.
- Diagnostic copies decoded: **30/30**.
- Formal structure pass: **0/30**.
- Diagnostic structure pass after minimal copies: **0/30**.
- Individual facts within 7--10 words: **137/450**; over 10 words: **312**.
- Document fact-word-bound pass after diagnostic repair: **0/30**.
- Formal review passes: style **9/30**, facts **29/30**, atomicity **29/30**.

The failure is not only a missing JSON bracket: no document satisfies all short-sentence bounds even after the minimal diagnostic repair.
