# SWAN dependency-path microfact pruner preflight

## Scope

This is a post-hoc development preflight over the frozen, strictly decoded
DeepSeek plans from `swan_deepseek_span_compiler1`. It tests whether a local
dependency-path pruner can shorten source-grounded subject/predicate/object
plans to 7--10 words without requesting new semantic plans.

All source documents and input plans are already observed. This is not an
independent validation, attack result, TPR, FPR, or domain-generalization
result.

## Frozen input

- Five paired development sources.
- Nine strictly decoded planning batches containing 270 plans.
- The one 29-item batch that failed the prior exact-30 decoder remains excluded.
- No new planning, candidate generation, source replacement, or plan repair.

## Base plan checks

A plan can enter dependency pruning only when:

- evidence is an exact case-sensitive substring of the frozen source;
- subject, predicate, and object are exact, ordered, nonoverlapping evidence
  spans;
- the three spans contain no period, question mark, exclamation mark, newline,
  or carriage return;
- span boundaries are alphanumeric or apostrophe characters;
- the subject does not begin with a first-, second-, or third-person unresolved
  pronoun;
- the evidence is not a question;
- a plan drawn from an initial conditional subordinate clause is rejected when
  the evidence begins with `if`, `unless`, `although`, `while`, or `when`.

The second-person forms `you`, `your`, and `yours` are explicitly included,
correcting the nonoverriding implementation observation in 7.18.

## Dependency pruning

The local parser is spaCy `en_core_web_sm`. For the mechanically compiled
subject/predicate/object sentence:

1. require one sentence with a verbal or auxiliary root;
2. locate an explicit nominal subject and an object or complement connected to
   the root;
3. retain the subject--root--complement dependency paths;
4. retain auxiliaries, passive auxiliaries, negation, particles, and
   prepositions on those paths;
5. retain compound, flat-name, numeric, possessive, and case dependents of the
   subject and complement;
6. if fewer than seven whitespace units remain, add only fixed-priority
   dependency modifiers: named/compound tokens, determiners, adjectival
   modifiers, then nonclausal adverbial modifiers nearest to the retained path;
7. reject rather than exceed ten units or invent a token.

Output units are an ordered subsequence of the compiled input. Only surrounding
comma, semicolon, colon, parenthesis, and quote characters are removed.
Negation and modal auxiliaries present in the compiled input must remain.

The pruned result must contain 7--10 whitespace-delimited words, exactly one
terminal period, one sentence, a verbal root, an explicit non-pronominal
subject, and an object or complement.

## Selection

Plans are processed in frozen document, batch, and array order. Select the first
15 pruned facts that:

- pass every base and dependency-pruning check;
- are normalized-unique;
- have maximum content-word Jaccard similarity at most 0.75 to earlier selected
  facts.

There is no fallback and no ranking by AMR, S2Match, watermark detector,
reviewer output, or model score. Fewer than 15 facts is a construction failure.

## Quality and AMR gates

After offline construction is frozen, each document receives one style and one
source-grounding review using DeepSeek at temperature zero. One connectivity
probe gives a fixed API cap of 11 calls. There are no retries.

Quality requires exactly 15 unique facts, 105--150 total words, all style
dimensions at least 4/5, no severe problem, faithfulness/atomicity/
self-containment at least 4/5, and no unsupported claim, contradiction,
duplicate, or issue item.

Only quality-passing documents may enter the local AMR parser. The frozen
bank100 graph gate remains: at least 10/15 sentences with 6--20 transformed
triples and at least ten count-compatible templates at `U >= 0.75`, with median
graph size 8--16. No S2Match optimization runs.

At least 3/5 documents must pass quality and graph gates to justify independent
validation. Otherwise this dependency-pruning route stops.

## Audit and recovery

The offline audit reconstructs all 270 plan checks, dependency paths, selected
facts, review requests and labels, parser-derived fields, and summary
statistics. It issues no new API, parser, S2Match, injection, detection, or
attack calls.

Completed recovery must preserve stable artifact hashes while network access,
spaCy loading, neural AMR parser loading, and S2Match execution are disabled.
