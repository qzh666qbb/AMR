"""Batched HF replacement for PMark/utils/sample.py:generate_next_sentences_hf.

Why: the official HF branch generates `num_sentences` continuations one at a
time with a stopping criterion that decodes the whole sequence at every step,
and it returns the *raw* continuation instead of the cleaned first new sentence
(the vLLM branch does the latter). Both make the HF path ~30x slower than vLLM
and change candidate semantics. This drop-in:
  * samples all candidates in one batched call (same temp/top_p/rep, same
    "stop once a row has more than one new sentence" rule, per-row check);
  * returns the cleaned first new sentence, exactly like the vLLM branch.
"""
import torch
from nltk.tokenize import sent_tokenize
from transformers import StoppingCriteria, StoppingCriteriaList

MAX_NEW_TOKENS = 60


class _BatchedSentenceEnd(StoppingCriteria):
    def __init__(self, tokenizer, prompt):
        self.tokenizer = tokenizer
        self.base = len(sent_tokenize(prompt))

    def __call__(self, input_ids, scores, **kwargs):
        for row in input_ids:
            text = self.tokenizer.decode(row, skip_special_tokens=True)
            if len(sent_tokenize(text)) <= self.base + 1:
                return False
        return True


def generate_next_sentences_hf(model, tokenizer, prompt, num_sentences, debug=False,
                               dedup=True, temperature=0.9, top_p=0.9,
                               repetition_penalty=1.05):
    ids = tokenizer.encode(prompt, return_tensors="pt").to(model.device)
    out = model.generate(
        ids, attention_mask=torch.ones_like(ids),
        num_return_sequences=num_sentences, do_sample=True,
        temperature=temperature, top_p=top_p, repetition_penalty=repetition_penalty,
        max_new_tokens=MAX_NEW_TOKENS,
        stopping_criteria=StoppingCriteriaList([_BatchedSentenceEnd(tokenizer, prompt)]),
        pad_token_id=tokenizer.pad_token_id,
    )
    n_prompt = len(sent_tokenize(prompt))
    sents = []
    for seq in out:
        cont = tokenizer.decode(seq[ids.size(1):], skip_special_tokens=True)
        parts = sent_tokenize(prompt + cont)
        if len(parts) > n_prompt:
            s = parts[n_prompt].replace("\n", "").replace("\u201c", '"').replace("\u201d", '"').rstrip()
            if not s or s[-1] not in {'.', '?', '!', '"'}:
                s += '.'
            sents.append(s)
    if dedup:
        sents = list(set(sents))
    return sents
