# Stop Rules

Stop before any paid request if:

- the manifest, source manifest, code, Bank50, environment, or budget hash
  differs;
- pilot authorization is absent or does not exactly match 2,401 calls and
  USD 6.7823448;
- current official price evidence is absent, older than 24 hours, or differs
  from the frozen peak cache-miss rates;
- `DEEPSEEK_API_KEY` is absent or has not been rotated after prior exposure;
- any command attempts to read `api.txt`, `1.txt`, a credential path, or
  `experiments/swan_count_neutral_final1/sealed`;
- another process holds the experiment writer lock.

Stop the current document, without source replacement, if:

- a reserved request is uncertain;
- a started slot is interrupted;
- request size exceeds 8,192 bytes;
- all 30 candidates in a slot fail the surface gate;
- local parser or S2Match execution fails;
- a phase call or dollar ceiling is reached.

Stop the entire experiment pending audit if:

- provider model identity or response schema changes;
- usage exceeds a reservation;
- a journal chain, response, slot, source, or contract hash differs;
- local frozen dependencies emit parser warnings or drift;
- any unregistered model, parser, S2Match, or detector call occurs.

Stop after pilot and do not authorize main if:

- fewer than 6/8 documents are structurally eligible;
- fewer than 6/8 pass two independent human baseline reviews;
- no C2 construction passes two independent human pair reviews.

Stop confirmatory detection if Gate A, C, D, matching, Gate B, or any
condition-specific FPR gate fails. Do not compensate by adding sources,
changing prompts, relaxing quality, changing thresholds, rerunning uncertain
calls, or selecting favorable conditions.

Stopping this route does not imply that SWAN is robust or that the
count-neutral effect is absent. It means the corresponding endpoint was not
estimated under this protocol.
