# Runtime Halt

Time: 2026-09-20T16:32:02Z  
State: permanently halted before any terminal document

The paid pilot was stopped after stderr emitted:

```text
gid=x Start paren present but individual is not a new concept
```

This warning was not captured by the frozen `utils.amr_utils` logging handler.
Continuing would violate the preregistered rule that every parser warning must
fail closed. The append-only paid-call journal therefore contains a permanent
`halt` event with reason:

```text
uncaptured_parser_warning:gid=x Start paren present but individual is not a new concept
```

## Frozen state at halt

- Provider calls: 446 complete, 0 uncertain, 0 invalid.
- Peak-price actual accounting: 87,278,700 nanodollars (USD 0.0872787).
- Complete generation slots: 8.
- Accepted slots (`S2Match >= 0.75`): 0.
- Fallback slots: 8.
- Maximum selected fallback score: 0.6451612903225806.
- Started but incomplete slot: allocation `feasibility2-pilot-0000`, slot 8.
- Terminal documents: 0.

No structure rate, human quality rate, baseline TPR, or complete 20-source
yield can be estimated from this interrupted run. The eight completed slots
are diagnostic evidence only and must not be presented as a completed cohort.
