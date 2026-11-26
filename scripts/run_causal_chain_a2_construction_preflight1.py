"""Score-blind C0--C4 construction feasibility preflight.

This uses only previously exposed/failed normal-length development sources.
It never imports or calls a parser, detector, scorer, model, or provider API.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments/causal_chain_a2_construction_preflight1"
SOURCE = ROOT / "experiments/swan_normal_completion1/private/sources/main.json"
PROTOCOL = OUT / "PROTOCOL.md"
TEST = ROOT / "scripts/test_causal_chain_a2_construction_preflight1.py"
NAMESPACE = "causal-chain-a2-construction-preflight1"
SAMPLE_N = 20
PASS_N = 16
WORD_RE = re.compile(r"[A-Za-z0-9]+(?:['’][A-Za-z0-9]+)*")
BOUNDARY_RE = re.compile(r"[.!?][\"'”’]?\s+(?=(?:[\"“])?[A-Z0-9])")
SPLIT_RE = re.compile(
    r"(?P<punct>[,;:])\s+(?=(?:[\"“])?(?:I|We|You|He|She|It|They|"
    r"This|That|These|Those|The|A|An|There|However|Meanwhile|But|Yet)\b)"
)
VERB_RE = re.compile(
    r"\b(?:am|is|are|was|were|be|been|being|has|have|had|do|does|did|"
    r"can|could|may|might|must|shall|should|will|would|"
    r"[A-Za-z]+(?:ed|ing|s))\b",
    re.I,
)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def tokens(text: str) -> list[str]:
    return WORD_RE.findall(text)


def sentence_spans(text: str) -> list[tuple[int, int]]:
    cuts = [0]
    for match in BOUNDARY_RE.finditer(text):
        cuts.append(match.end())
    cuts.append(len(text))
    spans = []
    for left, right in zip(cuts, cuts[1:]):
        while left < right and text[left].isspace():
            left += 1
        while right > left and text[right - 1].isspace():
            right -= 1
        if left < right:
            spans.append((left, right))
    return spans


def normalize_source(raw: str) -> str | None:
    text = re.sub(r"\s+", " ", raw).strip()
    spans = sentence_spans(text)
    selected = []
    for left, right in spans[:12]:
        selected.append(text[left:right])
        count = len(tokens(" ".join(selected)))
        if len(selected) >= 8 and 100 <= count <= 220:
            return " ".join(selected)
        if count > 220:
            return None
    return None


def merge_candidates(text: str) -> list[dict]:
    spans = sentence_spans(text)
    rows = []
    for index, ((left, right), (next_left, next_right)) in enumerate(zip(spans, spans[1:])):
        position = text.rfind(".", left, right)
        if position < 0 or len(tokens(text[left:right])) < 5 or len(tokens(text[next_left:next_right])) < 5:
            continue
        changed = text[:position] + ";" + text[position + 1:]
        if len(sentence_spans(changed)) == len(spans) - 1:
            rows.append({"sentence_index": index, "position": position, "before": ".", "after": ";"})
    return rows


def split_candidates(text: str) -> list[dict]:
    spans = sentence_spans(text)
    rows = []
    for index, (left, right) in enumerate(spans):
        sentence = text[left:right]
        for match in SPLIT_RE.finditer(sentence):
            position = left + match.start("punct")
            lhs, rhs = text[left:position], text[position + 1:right]
            if len(tokens(lhs)) < 4 or len(tokens(rhs)) < 4:
                continue
            if not VERB_RE.search(lhs) or not VERB_RE.search(rhs):
                continue
            changed = text[:position] + "." + text[position + 1:]
            if len(sentence_spans(changed)) == len(spans) + 1:
                rows.append({"sentence_index": index, "position": position,
                             "before": match.group("punct"), "after": "."})
    return rows


def apply(text: str, edits: list[dict]) -> str:
    chars = list(text)
    for edit in edits:
        if chars[edit["position"]] != edit["before"]:
            raise ValueError("edit binding changed")
        chars[edit["position"]] = edit["after"]
    return "".join(chars)


def pairs(text: str) -> list[tuple[dict, dict]]:
    return [
        (merge, split)
        for merge in merge_candidates(text)
        for split in split_candidates(text)
        if merge["sentence_index"] != split["sentence_index"]
        and abs(merge["sentence_index"] - split["sentence_index"]) > 1
    ]


def construct(source_id: str, text: str) -> dict:
    n = len(sentence_spans(text))
    merges = merge_candidates(text)
    candidates = pairs(text)
    base = {
        "source_id": source_id,
        "text_sha256": digest(text),
        "word_count": len(tokens(text)),
        "C0_units": n,
        "merge_candidate_count": len(merges),
        "split_candidate_count": len(split_candidates(text)),
        "pair_candidate_count": len(candidates),
    }
    if not merges:
        return {**base, "constructed": False, "failure": "no_merge_candidate"}
    if not candidates:
        return {**base, "constructed": False, "failure": "no_nonadjacent_merge_split_pair"}
    start = int(digest(NAMESPACE + ":pair:" + source_id), 16) % len(candidates)
    first = candidates[start]
    alternatives = [p for p in candidates if p != first and p[0]["position"] != first[0]["position"]
                    and p[1]["position"] != first[1]["position"]
                    and p[1]["before"] == first[1]["before"]]
    if not alternatives:
        return {**base, "constructed": False, "failure": "no_matched_C3_control"}
    second = alternatives[int(digest(NAMESPACE + ":control:" + source_id), 16) % len(alternatives)]
    c1_edits = [first[0]]
    c2_edits = [first[0], first[1]]
    c3_edits = [second[0], second[1]]
    c1, c2, c3 = apply(text, c1_edits), apply(text, c2_edits), apply(text, c3_edits)
    conditions = {
        "C0": {"text": text, "edits": [], "units": n},
        "C1": {"text": c1, "edits": c1_edits, "units": len(sentence_spans(c1))},
        "C2": {"text": c2, "edits": c2_edits, "units": len(sentence_spans(c2))},
        "C3": {"text": c3, "edits": c3_edits, "units": len(sentence_spans(c3))},
        "C4": {"text": text, "edits": [], "units": n},
    }
    invariant = (
        conditions["C1"]["units"] == n - 1
        and conditions["C2"]["units"] == n
        and conditions["C3"]["units"] == n
        and conditions["C4"]["text"] == conditions["C0"]["text"]
        and all(tokens(row["text"]) == tokens(text) for row in conditions.values())
        and all(len(row["text"]) == len(text) for row in conditions.values())
        and sorted((e["before"], e["after"]) for e in c2_edits)
        == sorted((e["before"], e["after"]) for e in c3_edits)
    )
    if not invariant:
        return {**base, "constructed": False, "failure": "invariant_failure"}
    return {**base, "constructed": True, "failure": None, "conditions": conditions}


def write_json(path: Path, value) -> None:
    if path.exists():
        raise FileExistsError(path)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def main() -> None:
    if any((OUT / name).exists() for name in ("SOURCES.json", "CONDITIONS.json", "RESULT.json", "STOP.json", "PASS.json")):
        raise FileExistsError("experiment outputs already exist")
    source_rows = json.loads(SOURCE.read_text())
    eligible = []
    for row in source_rows:
        text = normalize_source(row["text"])
        if text is not None:
            eligible.append({"source_id": row["locator"], "text": text, "text_sha256": digest(text)})
    eligible.sort(key=lambda row: digest(NAMESPACE + ":sample:" + row["source_id"]))
    selected = eligible[:SAMPLE_N]
    if len(selected) != SAMPLE_N:
        raise RuntimeError("fewer than 20 eligible development sources")
    source_manifest = {
        "source_file": str(SOURCE.relative_to(ROOT)), "source_file_sha256": sha(SOURCE),
        "source_role": "previously_exposed_failed_normal_length_development_pool",
        "selection": "first 20 by SHA256(namespace:sample:locator) after length-only eligibility",
        "eligibility": "first 8-12 deterministic sentences, 100-220 word tokens",
        "records": selected,
    }
    rows = [construct(row["source_id"], row["text"]) for row in selected]
    successes = sum(row["constructed"] for row in rows)
    failures = {}
    for row in rows:
        if not row["constructed"]:
            failures[row["failure"]] = failures.get(row["failure"], 0) + 1
    result = {
        "experiment": OUT.name, "status": "PASS" if successes >= PASS_N else "STOP",
        "sample_n": SAMPLE_N, "pass_threshold": PASS_N, "constructed": successes,
        "coverage": successes / SAMPLE_N, "failure_counts": failures,
        "score_blind": True, "parser_calls": 0, "detector_calls": 0,
        "scorer_calls": 0, "provider_calls": 0, "formal_sample_eligible": False,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / "SOURCES.json", source_manifest)
    write_json(OUT / "CONDITIONS.json", {"records": rows})
    write_json(OUT / "RESULT.json", result)
    terminal = {**result, "reason": None if successes >= PASS_N else "construction_coverage_below_16_of_20"}
    write_json(OUT / ("PASS.json" if successes >= PASS_N else "STOP.json"), terminal)
    manifest = {
        "protocol_sha256": sha(PROTOCOL), "script_sha256": sha(Path(__file__)),
        "test_sha256": sha(TEST), "source_sha256": sha(SOURCE),
        "sources_sha256": sha(OUT / "SOURCES.json"),
        "conditions_sha256": sha(OUT / "CONDITIONS.json"),
        "result_sha256": sha(OUT / "RESULT.json"),
        "terminal_sha256": sha(OUT / ("PASS.json" if successes >= PASS_N else "STOP.json")),
    }
    write_json(OUT / "MANIFEST.json", manifest)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
