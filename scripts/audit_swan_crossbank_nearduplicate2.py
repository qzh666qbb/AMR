"""Offline cross-cohort semantic and variable-invariant AMR near-duplicate audit."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import unicodedata


REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
MODEL_CACHE = Path.home() / ".cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots" / REVISION
SEMANTIC_PRIMARY = 0.95
SEMANTIC_REVIEW = 0.90
TEMPLATE_PRIMARY = 0.90
TEMPLATE_REVIEW = 0.80
MIN_NODE_RATIO = 0.80
TOP_K = 20
BINS = [-1.0, 0.50, 0.60, 0.70, 0.80, 0.85, 0.90, 0.95, 1.000001]

REMOTE_FILES = {
    "bank_inputs": "independent_banks2_runtime/private/BANK_INPUTS.json",
    "calibration_inputs": "independent_calibration2_runtime/private/INPUTS.json",
    "endpoint_sources": "independent_endpoint2_runtime/private/SOURCES.json",
    "endpoint_binding": "independent_endpoint2_runtime/private/BANK_BINDING.json",
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def stable_json(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text)).strip()


def pair_hash(left_group: str, left_sha: str, right_group: str, right_sha: str) -> str:
    return sha(stable_json([left_group, left_sha, right_group, right_sha]))


def classify(value: float, primary: float, review: float) -> str:
    if value >= primary:
        return "primary"
    if value >= review:
        return "review"
    return "below"


def histogram(values):
    counts = [0] * (len(BINS) - 1)
    for value in values:
        for i, (lo, hi) in enumerate(zip(BINS, BINS[1:])):
            if lo <= value < hi:
                counts[i] += 1
                break
        else:
            raise ValueError(f"similarity outside frozen bins: {value}")
    return [
        {"lower_inclusive": lo, "upper_exclusive": hi, "count": count}
        for lo, hi, count in zip(BINS, BINS[1:], counts)
    ]


def remote_bundle(root: Path):
    raw = {}
    hashes = {}
    for name, relative in REMOTE_FILES.items():
        data = (root / relative).read_bytes()
        raw[name] = json.loads(data)
        hashes[name] = sha(data)
    return {"raw": raw, "file_sha256": hashes}


def fetch_remote(connection_file: Path, root: str):
    lines = [line.strip() for line in connection_file.read_text().splitlines() if line.strip()]
    command = next(shlex.split(line) for line in lines if line.startswith("ssh "))
    secret_lines = [line for line in lines if not line.startswith("ssh ")]
    env = os.environ.copy()
    if secret_lines:
        env["SSHPASS"] = re.sub(
            r"^(?:密码|password|pass|pwd)\s*[:：=]\s*", "", secret_lines[0], flags=re.I
        )
        prefix, auth = ["sshpass", "-e"], ["-o", "NumberOfPasswordPrompts=1"]
    else:
        prefix, auth = [], ["-o", "BatchMode=yes"]
    remote = "python3 - --remote-worker --root " + shlex.quote(root)
    proc = subprocess.run(
        prefix + ["ssh", "-o", "ConnectTimeout=10"] + auth + command[1:] + [remote],
        input=Path(__file__).read_text(), capture_output=True, text=True, env=env, timeout=120,
    )
    if proc.returncode:
        raise RuntimeError(f"remote read failed with exit {proc.returncode}")
    return json.loads(proc.stdout)


def source_cohorts(raw):
    cohorts = {}
    bank = raw["bank_inputs"]
    for role in sorted({row["role"] for row in bank}):
        cohorts[role] = [
            {"sha": row["text_sha256"], "segments": row["sentences"]}
            for row in bank if row["role"] == role
        ]
    clean = [row for row in raw["calibration_inputs"] if row.get("condition") == "clean"]
    for role in sorted({row["role"] for row in clean}):
        cohorts[role] = [
            {"sha": row["text_sha256"], "segments": row["sentences"]}
            for row in clean if row["role"] == role
        ]
    endpoint = raw["endpoint_sources"]
    for role in sorted({row["role"] for row in endpoint}):
        cohorts["endpoint_" + role] = [
            {"sha": row["source_text_sha256"], "segments": [row["prompt"]]}
            for row in endpoint if row["role"] == role
        ]
    return cohorts


def model_manifest(model_root: Path):
    if not model_root.is_dir():
        raise FileNotFoundError(f"offline model snapshot missing: {model_root}")
    rows = []
    for path in sorted(p for p in model_root.rglob("*") if p.is_file()):
        data = path.read_bytes()
        rows.append([str(path.relative_to(model_root)), len(data), sha(data)])
    return {"revision": REVISION, "files": len(rows), "bytes": sum(x[1] for x in rows),
            "manifest_sha256": sha(stable_json(rows))}


def embed_cohorts(cohorts, model_root: Path):
    import numpy as np
    from sentence_transformers import SentenceTransformer

    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    model = SentenceTransformer(str(model_root), device="cpu")
    flat, owners = [], []
    for group in sorted(cohorts):
        for index, record in enumerate(cohorts[group]):
            segments = [normalize_text(x) for x in record["segments"]]
            if not segments or any(not x for x in segments):
                raise ValueError(f"empty normalized segment in {group}")
            for segment in segments:
                owners.append((group, index, len(segment)))
                flat.append(segment)
    embeddings = model.encode(
        flat, batch_size=64, show_progress_bar=False, convert_to_numpy=True,
        normalize_embeddings=True,
    ).astype("float64")
    if not np.isfinite(embeddings).all():
        raise ValueError("non-finite sentence embedding")
    sums = {group: [np.zeros(embeddings.shape[1]) for _ in records]
            for group, records in cohorts.items()}
    weights = {group: [0 for _ in records] for group, records in cohorts.items()}
    for vector, (group, index, weight) in zip(embeddings, owners):
        sums[group][index] += vector * weight
        weights[group][index] += weight
    result = {}
    for group in sorted(cohorts):
        matrix = np.stack(sums[group])
        matrix /= np.array(weights[group])[:, None]
        norms = np.linalg.norm(matrix, axis=1)
        if np.any(norms == 0):
            raise ValueError(f"zero document embedding in {group}")
        result[group] = matrix / norms[:, None]
        if not np.isfinite(result[group]).all():
            raise ValueError(f"non-finite document embedding in {group}")
    return result


def semantic_comparisons(cohorts, embeddings):
    import numpy as np

    output = {}
    names = sorted(cohorts)
    for i, left in enumerate(names):
        for right in names[i + 1:]:
            # ``einsum`` avoids a spurious floating-point status flag observed
            # in the local Accelerate-backed matrix multiplication while still
            # computing the frozen row-wise cosine dot products exactly.
            scores = np.einsum("ik,jk->ij", embeddings[left], embeddings[right],
                               optimize=False)
            if not np.isfinite(scores).all():
                raise ValueError(f"non-finite semantic score in {left}__{right}")
            values = scores.ravel().tolist()
            ranked = sorted(
                ((float(scores[a, b]), a, b) for a in range(scores.shape[0])
                 for b in range(scores.shape[1])), reverse=True
            )
            primary = sum(value >= SEMANTIC_PRIMARY for value in values)
            review = sum(SEMANTIC_REVIEW <= value < SEMANTIC_PRIMARY for value in values)
            output[left + "__" + right] = {
                "denominator": len(values), "primary_count": primary,
                "review_count": review, "max": max(values),
                "mean": float(np.mean(values)), "histogram": histogram(values),
                "top_pairs": [
                    {"pair_sha256": pair_hash(left, cohorts[left][a]["sha"], right,
                                               cohorts[right][b]["sha"]),
                     "similarity": value, "classification": classify(
                         value, SEMANTIC_PRIMARY, SEMANTIC_REVIEW)}
                    for value, a, b in ranked[:TOP_K]
                ],
            }
    return output


def graph_features(text: str):
    import penman
    import networkx as nx

    graph = penman.decode(text)
    concepts = {triple.source: str(triple.target) for triple in graph.instances()}
    attrs = {var: [] for var in concepts}
    for triple in graph.attributes():
        attrs.setdefault(triple.source, []).append((triple.role, str(triple.target)))
    nxg = nx.MultiDiGraph()
    for var, concept in concepts.items():
        label = json.dumps([concept, sorted(attrs.get(var, []))], separators=(",", ":"))
        nxg.add_node(var, label=label)
    for triple in graph.edges():
        nxg.add_edge(triple.source, triple.target, role=triple.role)
    current = {node: sha(nxg.nodes[node]["label"].encode()) for node in nxg.nodes}
    bag = Counter("0:" + value for value in current.values())
    for round_index in (1, 2):
        nxt = {}
        for node in nxg.nodes:
            neighbors = []
            for _, target, data in nxg.out_edges(node, data=True):
                neighbors.append("o:" + data["role"] + ":" + current[target])
            for source, _, data in nxg.in_edges(node, data=True):
                neighbors.append("i:" + data["role"] + ":" + current[source])
            nxt[node] = sha((current[node] + "|" + "|".join(sorted(neighbors))).encode())
        current = nxt
        bag.update(str(round_index) + ":" + value for value in current.values())
    return {"graph": nxg, "bag": bag, "nodes": nxg.number_of_nodes(),
            "edges": nxg.number_of_edges()}


def weighted_jaccard(left: Counter, right: Counter) -> float:
    keys = left.keys() | right.keys()
    denominator = sum(max(left[key], right[key]) for key in keys)
    return sum(min(left[key], right[key]) for key in keys) / denominator if denominator else 1.0


def graph_isomorphic(left, right) -> bool:
    import networkx as nx
    node_match = nx.algorithms.isomorphism.categorical_node_match("label", None)
    edge_match = nx.algorithms.isomorphism.categorical_multiedge_match("role", None)
    return nx.is_isomorphic(left, right, node_match=node_match, edge_match=edge_match)


def template_comparisons(binding):
    banks = {key: binding["banks"][key] for key in ("public", "a", "b")}
    parsed = {key: [graph_features(text) for text in values] for key, values in banks.items()}
    output = {}
    for i, left in enumerate(sorted(banks)):
        for right in sorted(banks)[i + 1:]:
            rows = []
            for a, lgraph in enumerate(parsed[left]):
                for b, rgraph in enumerate(parsed[right]):
                    score = weighted_jaccard(lgraph["bag"], rgraph["bag"])
                    ratio = min(lgraph["nodes"], rgraph["nodes"]) / max(
                        lgraph["nodes"], rgraph["nodes"])
                    exact = False
                    if (lgraph["nodes"], lgraph["edges"]) == (rgraph["nodes"], rgraph["edges"]):
                        exact = graph_isomorphic(lgraph["graph"], rgraph["graph"])
                    rows.append((score, ratio, exact, a, b))
            primary = sum(score >= TEMPLATE_PRIMARY and ratio >= MIN_NODE_RATIO
                          for score, ratio, _, _, _ in rows)
            review = sum(TEMPLATE_REVIEW <= score < TEMPLATE_PRIMARY and ratio >= MIN_NODE_RATIO
                         for score, ratio, _, _, _ in rows)
            ranked = sorted(rows, reverse=True)
            values = [row[0] for row in rows]
            eligible_values = [score for score, ratio, _, _, _ in rows
                               if ratio >= MIN_NODE_RATIO]
            output[left + "__" + right] = {
                "denominator": len(rows), "primary_count": primary, "review_count": review,
                "exact_isomorphic_count": sum(row[2] for row in rows), "max": max(values),
                "max_similarity_node_ratio_eligible": (
                    max(eligible_values) if eligible_values else None
                ),
                "mean": sum(values) / len(values), "histogram": histogram(values),
                "top_pairs": [
                    {"pair_sha256": pair_hash(left, sha(banks[left][a].encode()), right,
                                               sha(banks[right][b].encode())),
                     "similarity": score, "node_ratio": ratio, "exact_isomorphic": exact,
                     "left_nodes": parsed[left][a]["nodes"],
                     "right_nodes": parsed[right][b]["nodes"],
                     "classification": ("primary" if score >= TEMPLATE_PRIMARY and ratio >= MIN_NODE_RATIO
                                            else "review" if score >= TEMPLATE_REVIEW and ratio >= MIN_NODE_RATIO
                                            else "below")}
                    for score, ratio, exact, a, b in ranked[:TOP_K]
                ],
            }
    return output


def run(bundle, model_root: Path):
    cohorts = source_cohorts(bundle["raw"])
    model = model_manifest(model_root)
    embeddings = embed_cohorts(cohorts, model_root)
    semantic = semantic_comparisons(cohorts, embeddings)
    templates = template_comparisons(bundle["raw"]["endpoint_binding"])
    return {
        "schema": "swan-crossbank-nearduplicate-audit-v2",
        "protocol": {
            "semantic_primary": SEMANTIC_PRIMARY, "semantic_review": SEMANTIC_REVIEW,
            "template_primary": TEMPLATE_PRIMARY, "template_review": TEMPLATE_REVIEW,
            "template_min_node_ratio": MIN_NODE_RATIO, "top_k": TOP_K, "bins": BINS,
        },
        "remote_file_sha256": bundle["file_sha256"], "model": model,
        "cohort_sizes": {key: len(value) for key, value in cohorts.items()},
        "semantic_cross_cohort": semantic, "template_cross_bank": templates,
        "totals": {
            "semantic_pairs": sum(x["denominator"] for x in semantic.values()),
            "semantic_primary": sum(x["primary_count"] for x in semantic.values()),
            "semantic_review": sum(x["review_count"] for x in semantic.values()),
            "template_pairs": sum(x["denominator"] for x in templates.values()),
            "template_primary": sum(x["primary_count"] for x in templates.values()),
            "template_review": sum(x["review_count"] for x in templates.values()),
            "template_exact_isomorphic": sum(x["exact_isomorphic_count"] for x in templates.values()),
        },
        "limitations": [
            "high semantic similarity is not evidence of plagiarism or leakage",
            "MiniLM document vectors are length-weighted means of sentence vectors",
            "semantic event-level overlap requires separate human review",
            "WL-Jaccard is an invariant structural screen, not semantic graph equivalence",
            "no detector, generation, attack, quality, or causal outcome was evaluated",
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--remote-worker", action="store_true")
    parser.add_argument("--root")
    parser.add_argument("--connection-file")
    parser.add_argument("--output")
    args = parser.parse_args()
    if args.remote_worker:
        print(json.dumps(remote_bundle(Path(args.root)), sort_keys=True))
        return
    if not args.connection_file or not args.root or not args.output:
        parser.error("--connection-file, --root and --output are required")
    bundle = fetch_remote(Path(args.connection_file), args.root)
    result = run(bundle, MODEL_CACHE)
    result["script_sha256"] = sha(Path(__file__).read_bytes())
    result["protocol_sha256"] = sha(
        (Path(args.output).parent / "PROTOCOL.md").read_bytes()
    )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()

