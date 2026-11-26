"""PMark v2 generation patch: batched HF continuation with chat templating.

Two fixes vs the official HF branch:
  * the Qwen2.5-3B-Instruct model is prompted through its chat template with a
    strict "plain-text continuation" system prompt (removes Q&A/list style);
  * candidates are sampled in one batch and the cleaned first new sentence is
    returned (the vLLM branch semantics), instead of raw continuations.
"""
import torch
from nltk.tokenize import sent_tokenize

MAX_NEW_TOKENS = 60

SYSTEM = ("You are a plain-text continuation engine. Continue the user text in the "
          "same style and register. Output ONLY the continuation. Never ask questions, "
          "never answer questions, never use lists, headings, Q/A pairs, or meta-commentary.")


def render(tokenizer, text):
    msgs = [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": "Continue the following text seamlessly:\n\n" + text}]
    return tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)


def generate_next_sentences_hf(model, tokenizer, prompt, num_sentences, debug=False,
                               dedup=True, temperature=0.9, top_p=0.9,
                               repetition_penalty=1.05):
    enc = tokenizer(render(tokenizer, prompt), return_tensors="pt", add_special_tokens=False)
    ids = enc["input_ids"].to(model.device)
    out = model.generate(
        ids, attention_mask=torch.ones_like(ids),
        num_return_sequences=num_sentences, do_sample=True,
        temperature=temperature, top_p=top_p, repetition_penalty=repetition_penalty,
        max_new_tokens=MAX_NEW_TOKENS, pad_token_id=tokenizer.pad_token_id,
    )
    sents = []
    for seq in out:
        cont = tokenizer.decode(seq[ids.size(1):], skip_special_tokens=True)
        parts = sent_tokenize(cont.strip())
        if not parts:
            continue
        s = parts[0].replace("\n", "").replace("\u201c", '"').replace("\u201d", '"').rstrip()
        if not s or s[-1] not in {'.', '?', '!', '"'}:
            s += '.'
        sents.append(s)
    if dedup:
        sents = list(set(sents))
    return sents
