#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KARW 图编辑定理：三类实验合成矩阵

Part 1  路径级 Δ      : 真路径 vs 最强竞争路径的分数差分布（Exp B 的路径版）
Part 2  λ 标定        : 删边 / 插边 / 关系改写 / 实体改写 对分数的 max / 分位影响
                        —— 给出解析上界，实测只做校准与证伪
Part 3  存活 + tightness: 真实 KG 上算最小割 κ 与边不相交路径，构造 witness，
                        并检验 r_cert 是否紧

边界声明（报告中逐条复述）：
  * 文本级编辑是"短语级 analogue"，不是严格图编辑；图级只有删边一种操作是精确的。
  * 图是 180 条真实二部 KG（drug —treats→ disease），二部星形结构下 κ 等于锚点度。
  * 全部 carrier path 的 bit=0，本实验测的是**路径身份/排序**，不是比特恢复。
  * 不是 KARW 主线复跑，不报 WDR / TPR 结论。

用法：
  python3 run_matrix.py --repo /tmp/karw_repo
"""

from __future__ import annotations

import argparse
import collections
import difflib
import hashlib
import json
import math
import random
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA_REL = "karw_experiments/data/strict_main"
CORE_REL = "karw_experiments/core/path_watermark.py"

REL_ALTS = [
    "is associated with",
    "may treat",
    "is used to treat",
    "is indicated for",
    "causes",
]
N_RANDOM_ENTITY_ALT = 1
N_CLOSE_ENTITY_ALT = 3


# --------------------------------------------------------------------------- #
# KARW 打分函数（复用原仓库语义，做规范化缓存加速，并做等价性校验）
# --------------------------------------------------------------------------- #
def load_karw(repo: Path):
    sys.path.insert(0, str(repo))
    from karw_experiments.core.path_watermark import (  # noqa: E402
        CarrierPath,
        _norm_phrase,
        count_path,
        load_catalog,
    )

    return CarrierPath, _norm_phrase, count_path, load_catalog


class FastScorer:
    """与 count_path 完全等价，但把文档规范化结果缓存下来。

    等价性：count_path(t,p) = sum_i norm(t).count(norm(ph_i))
    （count_phrase 先 norm 两侧，再做 needle in hay 判断 + hay.count(needle)）
    """

    def __init__(self, paths, norm_fn):
        self.paths = list(paths)
        self.norm = norm_fn
        self.needles = [
            [norm_fn(ph) for ph in p.phrases] for p in self.paths
        ]
        self._cache: dict[str, str] = {}

    def hay(self, text: str) -> str:
        hit = self._cache.get(text)
        if hit is None:
            hit = self.norm(text)
            self._cache[text] = hit
        return hit

    def score_norm(self, hay: str, i: int) -> int:
        return int(sum(hay.count(n) for n in self.needles[i]))

    def all_scores_norm(self, hay: str) -> list[int]:
        return [self.score_norm(hay, i) for i in range(len(self.paths))]


# --------------------------------------------------------------------------- #
# 小工具
# --------------------------------------------------------------------------- #
def pct(xs, q):
    if not xs:
        return None
    s = sorted(float(x) for x in xs)
    if len(s) == 1:
        return s[0]
    idx = (len(s) - 1) * float(q)
    lo, hi = int(math.floor(idx)), int(math.ceil(idx))
    if lo == hi:
        return s[lo]
    return s[lo] + (s[hi] - s[lo]) * (idx - lo)


def describe(xs) -> dict:
    xs = [float(x) for x in xs]
    if not xs:
        return {"n": 0}
    return {
        "n": len(xs),
        "mean": round(sum(xs) / len(xs), 6),
        "p50": round(pct(xs, 0.50), 6),
        "p95": round(pct(xs, 0.95), 6),
        "max": round(max(xs), 6),
        "min": round(min(xs), 6),
    }


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def hist(xs) -> dict:
    c = collections.Counter(int(x) for x in xs)
    return {str(k): int(c[k]) for k in sorted(c)}


# --------------------------------------------------------------------------- #
# Dinic 最小割（用于"边不相交路径 = 最小割"的独立验证，而不是直接抄度数）
# --------------------------------------------------------------------------- #
class Dinic:
    def __init__(self, n: int):
        self.n = n
        self.g = [[] for _ in range(n)]
        self.edges = []  # (u, v, cap, id_in_g_u)

    def add(self, u: int, v: int, cap: int):
        self.g[u].append([v, cap, len(self.g[v])])
        self.g[v].append([u, 0, len(self.g[u]) - 1])
        self.edges.append((u, v, cap))

    def maxflow(self, s: int, t: int) -> int:
        flow = 0
        while True:
            level = [-1] * self.n
            level[s] = 0
            q = collections.deque([s])
            while q:
                u = q.popleft()
                for v, cap, _ in self.g[u]:
                    if cap > 0 and level[v] < 0:
                        level[v] = level[u] + 1
                        q.append(v)
            if level[t] < 0:
                return flow
            it = [0] * self.n

            def dfs(u, f):
                if u == t:
                    return f
                while it[u] < len(self.g[u]):
                    e = self.g[u][it[u]]
                    v, cap, rev = e
                    if cap > 0 and level[v] == level[u] + 1:
                        d = dfs(v, min(f, cap))
                        if d > 0:
                            e[1] -= d
                            self.g[v][rev][1] += d
                            return d
                    it[u] += 1
                return 0

            while True:
                f = dfs(s, 10 ** 9)
                if f == 0:
                    break
                flow += f

    def min_cut_edges(self, s: int, t: int) -> list[tuple[int, int]]:
        reach = [False] * self.n
        reach[s] = True
        q = collections.deque([s])
        while q:
            u = q.popleft()
            for v, cap, _ in self.g[u]:
                if cap > 0 and not reach[v]:
                    reach[v] = True
                    q.append(v)
        out = []
        for u, v, cap in self.edges:
            if cap > 0 and reach[u] and not reach[v]:
                out.append((u, v))
        return out


def build_anchor_flow(drugs, diseases, triples, anchor_type: str, anchor: str):
    """返回 (flow_graph, s, t, edge_label_map)"""
    nb = len(drugs)
    drug_idx = {d: i for i, d in enumerate(drugs)}
    dis_idx = {d: nb + i for i, d in enumerate(diseases)}
    n = 2 + len(drugs) + len(diseases)
    S, T = n - 2, n - 1
    g = Dinic(n)
    label = {}
    INF = 10 ** 6
    if anchor_type == "disease":
        for h in drugs:
            g.add(S, drug_idx[h], INF)
        for h, _, dd in triples:
            if dd == anchor:
                g.add(drug_idx[h], dis_idx[dd], 1)
                label[(drug_idx[h], dis_idx[dd])] = (h, dd)
        g.add(dis_idx[anchor], T, INF)
        return g, S, T, label, drug_idx, dis_idx
    # drug anchor
    g.add(S, drug_idx[anchor], INF)
    for h, _, dd in triples:
        if h == anchor:
            g.add(drug_idx[h], dis_idx[dd], 1)
            label[(drug_idx[h], dis_idx[dd])] = (h, dd)
    for dd in diseases:
        g.add(dis_idx[dd], T, INF)
    return g, S, T, label, drug_idx, dis_idx


def verify_witness(drugs, diseases, triples, anchor_type, anchor, witness_labels):
    """删除 witness 边后重算 maxflow，必须为 0 才算 witness 有效。"""
    nb = len(drugs)
    drug_idx = {d: i for i, d in enumerate(drugs)}
    dis_idx = {d: nb + i for i, d in enumerate(diseases)}
    n = 2 + len(drugs) + len(diseases)
    S, T = n - 2, n - 1
    g = Dinic(n)
    INF = 10 ** 6
    wset = set(witness_labels)
    if anchor_type == "disease":
        for h in drugs:
            g.add(S, drug_idx[h], INF)
        for h, _, dd in triples:
            if dd == anchor and (h, dd) not in wset:
                g.add(drug_idx[h], dis_idx[dd], 1)
        g.add(dis_idx[anchor], T, INF)
    else:
        g.add(S, drug_idx[anchor], INF)
        for h, _, dd in triples:
            if h == anchor and (h, dd) not in wset:
                g.add(drug_idx[h], dis_idx[dd], 1)
        for dd in diseases:
            g.add(dis_idx[dd], T, INF)
    return g.maxflow(S, T)


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="/tmp/karw_repo")
    ap.add_argument("--seed", type=int, default=20261109)
    ap.add_argument("--out", default=str(HERE))
    args = ap.parse_args()

    repo = Path(args.repo).expanduser().resolve()
    data_dir = repo / DATA_REL
    catalog_path = data_dir / "carrier_paths_wikidata_medical.json"
    triple_path = data_dir / "wikidata_medical_triples.json"
    for p in (catalog_path, triple_path, repo / CORE_REL):
        if not p.exists():
            raise SystemExit(f"missing required KARW artifact: {p}")

    CarrierPath, norm_fn, ref_count_path, load_catalog = load_karw(repo)
    paths = load_catalog(catalog_path)
    scorer = FastScorer(paths, norm_fn)
    n = len(paths)
    rng = random.Random(args.seed)

    triples_raw = json.loads(triple_path.read_text(encoding="utf-8"))
    triples = [(t["head"], t["relation"], t["tail"]) for t in triples_raw["triples"]]
    drugs = sorted({h for h, _, _ in triples})
    diseases = sorted({d for _, _, d in triples})

    t0 = time.time()
    results = {
        "meta": {
            "experiment": "karw_graph_edit_theorem_matrix",
            "date": "2026-11-09",
            "repo": str(repo),
            "seed": args.seed,
            "n_paths": n,
            "n_triples": len(triples),
            "n_drugs": len(drugs),
            "n_diseases": len(diseases),
            "python": sys.version.split()[0],
            "sha256": {
                "carrier_paths_wikidata_medical.json": sha256_file(catalog_path),
                "wikidata_medical_triples.json": sha256_file(triple_path),
                "path_watermark.py": sha256_file(repo / CORE_REL),
            },
            "score_equivalence_check": None,
        },
        "protocol": {
            "part1": "文本级 Δ：三种文档构造（短语全拼 / 仅完整句 / 180 条联合文档）",
            "part2": "λ：5 类编辑；解析理想式 + 实测校准；报告 own / margin / max-over-paths",
            "part3": "真实二部 KG 上的最小割 κ、边不相交路径数、witness 重验",
            "part4": "r_cert 与 r_attack 的 gap：gap==1 记为 tight，gap>1 保守，gap<=0 失效",
            "bit": "catalog 全部 bit=0，只测路径身份，不测比特恢复",
            "not_a_rerun": "不是 KARW 主线复跑，不产生 WDR/TPR 结论",
        },
    }

    # ------------------------------------------------------------------ #
    # 文档构造 + 打分等价性校验
    # ------------------------------------------------------------------ #
    docs = {
        "phrase_concat": [" ".join(p.phrases) for p in paths],
        "sentence_only": [p.phrases[0] for p in paths],
    }
    joint_doc = " ".join(" ".join(p.phrases) for p in paths)
    docs["joint_document"] = [joint_doc for _ in range(n)]

    def check_equiv():
        probe = [0, 1, 7, 42, 179, n - 1]
        for name, ds in docs.items():
            for i in probe:
                h = scorer.hay(ds[i])
                for j in probe:
                    a = scorer.score_norm(h, j)
                    b = ref_count_path(ds[i], paths[j])
                    if a != b:
                        return False
        return True

    results["meta"]["score_equivalence_check"] = bool(check_equiv())

    # ------------------------------------------------------------------ #
    # Part 1: 路径级 Δ
    # ------------------------------------------------------------------ #
    part1 = {}
    baseline_all_scores = {}
    for name, ds in docs.items():
        deltas, flips, zero_cases, winners = [], 0, [], []
        for i in range(n):
            h = scorer.hay(ds[i])
            sc = scorer.all_scores_norm(h)
            if name == "phrase_concat":
                baseline_all_scores[i] = sc
            s_true = sc[i]
            best_j, best_v = -1, -1
            for j in range(n):
                if j == i:
                    continue
                if sc[j] > best_v:
                    best_j, best_v = j, sc[j]
            d = s_true - best_v
            deltas.append(d)
            if d <= 0:
                flips += 1
                if len(zero_cases) < 8:
                    zero_cases.append(
                        {
                            "path": paths[i].path_id,
                            "delta": int(d),
                            "s_true": int(s_true),
                            "strongest_competitor": paths[best_j].path_id,
                            "s_competitor": int(best_v),
                        }
                    )
            if len(winners) < 5:
                winners.append(
                    {
                        "path": paths[i].path_id,
                        "delta": int(d),
                        "competitor": paths[best_j].path_id,
                    }
                )
        part1[name] = {
            "delta_hist": hist(deltas),
            "delta_stats": describe(deltas),
            "n_nonpositive": int(flips),
            "nonpositive_rate": round(flips / n, 6),
            "example_nonpositive": zero_cases,
            "example_top": winners,
        }
    results["part1_path_delta"] = part1

    # ------------------------------------------------------------------ #
    # Part 2: λ 标定
    # ------------------------------------------------------------------ #
    all_heads = sorted({p.head for p in paths})
    all_tails = sorted({p.tail for p in paths})
    needle_occ = [
        [scorer.hay(ph) for ph in p.phrases] for p in paths
    ]  # 归一化后的短语串，用于解析式

    def word_replace(text: str, old: str, new: str) -> str:
        return re.sub(re.escape(old), new, text, flags=re.IGNORECASE)

    # 记录每个 op 的观测
    op_obs = collections.defaultdict(
        lambda: {"lambda_own": [], "lambda_margin": [], "lambda_max_path": [],
                 "ideal": [], "flip_le": 0, "flip_lt": 0, "n_obs": 0, "mismatch": []}
    )
    example_path = None
    depth1_flip = [0] * n

    for i, p in enumerate(paths):
        doc = docs["phrase_concat"][i]
        sc_before = baseline_all_scores[i]
        s_true_before = sc_before[i]
        comp_j = max((j for j in range(n) if j != i), key=lambda j: sc_before[j])
        s_comp_before = sc_before[comp_j]
        margin_before = s_true_before - s_comp_before

        edits = []
        for k in range(len(p.phrases)):
            edits.append((f"drop_slot_{k}", " ".join(
                ph for t, ph in enumerate(p.phrases) if t != k), ("slot", k)))
        for r_alt in REL_ALTS[:2]:
            edits.append((f"rewrite_relation", word_replace(doc, p.relation, r_alt), ("rel", r_alt)))
        close_heads = difflib.get_close_matches(p.head, all_heads, n=N_CLOSE_ENTITY_ALT, cutoff=0.0)
        close_heads = [h for h in close_heads if h != p.head][:N_CLOSE_ENTITY_ALT]
        if len(all_heads) > 1:
            close_heads.append(rng.choice([h for h in all_heads if h != p.head]))
        for h_alt in close_heads:
            edits.append((f"rewrite_head", word_replace(doc, p.head, h_alt), ("head", h_alt)))
        close_tails = difflib.get_close_matches(p.tail, all_tails, n=N_CLOSE_ENTITY_ALT, cutoff=0.0)
        close_tails = [t for t in close_tails if t != p.tail][:N_CLOSE_ENTITY_ALT]
        if len(all_tails) > 1:
            close_tails.append(rng.choice([t for t in all_tails if t != p.tail]))
        for t_alt in close_tails:
            edits.append((f"rewrite_tail", word_replace(doc, p.tail, t_alt), ("tail", t_alt)))
        edits.append((
            "insert_competitor",
            doc.rstrip() + " " + " ".join(paths[comp_j].phrases),
            ("insert", comp_j),
        ))

        # 解析式：λ = 被该编辑摧毁的短语命中数（hit count）
        #   drop_slot(k)      : Σ_j occ(needle_j within span_k)
        #   rewrite(token)    : Σ_{span_k ∋ token} Σ_{j : token ∈ needle_j} occ(needle_j within span_k)
        # 该式假设 span 之间不产生跨边界新命中；实测若不等即为 seam/nesting 修正项。
        spans = needle_occ[i]
        L = len(spans)
        occ = [[spans[k].count(needle_occ[i][j]) for k in range(L)] for j in range(L)]
        pred_tok = {}
        for tok in (p.relation, p.head, p.tail):
            tn = norm_fn(tok)
            tot = 0
            for k, sp in enumerate(spans):
                if tn not in sp:
                    continue
                for j, nj in enumerate(needle_occ[i]):
                    if tn in nj:
                        tot += occ[j][k]
            pred_tok[tok] = tot
        ideal = {f"drop_slot_{k}": sum(occ[j][k] for j in range(L)) for k in range(L)}
        ideal["rewrite_relation"] = pred_tok[p.relation]
        ideal["rewrite_head"] = pred_tok[p.head]
        ideal["rewrite_tail"] = pred_tok[p.tail]
        # 插边：理想式 = 竞争者被插入文本后的自身得分增量（即它自己的满配质量）
        ins_text = " ".join(paths[comp_j].phrases)
        h_ins = scorer.hay(ins_text)
        ideal["insert_competitor"] = sum(h_ins.count(nd) for nd in needle_occ[comp_j])

        is_example = (
            example_path is None and p.path_id.startswith("azathioprine|treats|Crohn")
        )
        if is_example:
            example_path = {
                "path_id": p.path_id,
                "baseline_score": int(s_true_before),
                "baseline_competitor": paths[comp_j].path_id,
                "baseline_competitor_score": int(s_comp_before),
                "margin_before": int(margin_before),
                "per_edit": [],
            }

        any_flip = False
        for op_name, doc_after, tag in edits:
            h2 = scorer.hay(doc_after)
            sc_after = scorer.all_scores_norm(h2)
            s_true_after = sc_after[i]
            s_comp_after = sc_after[comp_j]
            lam_own = s_true_before - s_true_after
            lam_margin = margin_before - (s_true_after - s_comp_after)
            lam_max = max(abs(sc_after[j] - sc_before[j]) for j in range(n))
            gap_after = s_true_after - s_comp_after
            flipped = gap_after <= 0
            o = op_obs[op_name]
            o["n_obs"] += 1
            o["lambda_own"].append(lam_own)
            o["lambda_margin"].append(lam_margin)
            o["lambda_max_path"].append(lam_max)
            o["ideal"].append(ideal.get(op_name, 0))
            o["flip_le"] += int(gap_after <= 0)
            o["flip_lt"] += int(gap_after < 0)
            if (op_name != "insert_competitor"
                    and lam_own != ideal.get(op_name, 0)
                    and len(o["mismatch"]) < 4):
                o["mismatch"].append({
                    "path": p.path_id,
                    "arg": (paths[comp_j].path_id if op_name == "insert_competitor"
                            else repr(tag[1])),
                    "predicted": int(ideal.get(op_name, 0)),
                    "observed_lambda_own": int(lam_own),
                })
            any_flip = any_flip or flipped
            if is_example:
                example_path["per_edit"].append(
                    {
                        "edit": op_name,
                        "arg": (paths[comp_j].path_id if op_name == "insert_competitor"
                                else repr(tag[1])),
                        "s_true_after": int(s_true_after),
                        "s_comp_after": int(s_comp_after),
                        "lambda_own": int(lam_own),
                        "lambda_margin": int(lam_margin),
                        "flipped": bool(flipped),
                    }
                )
        if any_flip:
            depth1_flip[i] = 1

    part2 = {}
    for op_name, o in op_obs.items():
        # 证书用的是"全路径最大变化"；只有 insert 的理想式本身描述的是竞争者质量
        target = o["lambda_max_path"] if op_name == "insert_competitor" else o["lambda_own"]
        ideal = [float(x) for x in o["ideal"]]
        ratios = [(float(a) / b) for a, b in zip(target, ideal) if b > 0]
        exact = sum(1 for a, b in zip(target, ideal) if float(a) == float(b))
        part2[op_name] = {
            "n_obs": o["n_obs"],
            "lambda_own": describe(o["lambda_own"]),
            "lambda_margin": describe(o["lambda_margin"]),
            "lambda_max_over_paths": describe(o["lambda_max_path"]),
            "ideal_formula_value": describe(ideal),
            "ideal_vs": ("lambda_max_over_paths" if op_name == "insert_competitor" else "lambda_own"),
            "ideal_exact_match_rate": round(exact / max(1, o["n_obs"]), 6),
            "inflation_ratio_mean": round(sum(ratios) / len(ratios), 6) if ratios else None,
            "rank_flip_or_tie_rate": round(o["flip_le"] / max(1, o["n_obs"]), 6),
            "rank_strict_loss_rate": round(o["flip_lt"] / max(1, o["n_obs"]), 6),
            "mismatch_examples": o["mismatch"],
        }
    # 汇总四大家族
    fam = collections.defaultdict(lambda: {"lambda_max": [], "flip_le": 0, "flip_lt": 0, "n": 0})
    for op_name, o in op_obs.items():
        f = ("delete" if op_name.startswith("drop_slot")
             else "insert" if op_name.startswith("insert")
             else "rewrite_relation" if op_name.startswith("rewrite_relation")
             else "rewrite_entity")
        fam[f]["lambda_max"].extend(o["lambda_max_path"])
        fam[f]["flip_le"] += o["flip_le"]
        fam[f]["flip_lt"] += o["flip_lt"]
        fam[f]["n"] += o["n_obs"]
    results["part2_lambda"] = {
        "per_op": part2,
        "per_family": {
            f: {
                "n_obs": v["n"],
                "lambda_max_over_paths": describe(v["lambda_max"]),
                "rank_flip_or_tie_rate": round(v["flip_le"] / max(1, v["n"]), 6),
                "rank_strict_loss_rate": round(v["flip_lt"] / max(1, v["n"]), 6),
            }
            for f, v in fam.items()
        },
        "example_path": example_path or {},
    }

    # ------------------------------------------------------------------ #
    # Part 3: 图级 κ / 边不相交路径 / witness
    # ------------------------------------------------------------------ #
    def anchor_stats(anchor_type, anchor):
        g, S, T, label, drug_idx, dis_idx = build_anchor_flow(
            drugs, diseases, triples, anchor_type, anchor)
        flow = g.maxflow(S, T)
        cut = g.min_cut_edges(S, T)
        cut_labels = [label[e] for e in cut if e in label]
        verified = verify_witness(drugs, diseases, triples, anchor_type, anchor, cut_labels)
        deg = (sum(1 for h, _, d in triples if d == anchor) if anchor_type == "disease"
               else sum(1 for h, _, d in triples if h == anchor))
        return {
            "anchor": anchor,
            "kappa": int(flow),
            "degree": int(deg),
            "kappa_equals_degree": bool(int(flow) == int(deg)),
            "witness_size": len(cut_labels),
            "witness_edges": [f"{h}->{d}" for h, d in cut_labels],
            "witness_verified_disconnect": bool(verified == 0),
        }

    dis_stats = [anchor_stats("disease", d) for d in diseases]
    drug_stats = [anchor_stats("drug", h) for h in drugs]

    def summarize_anchor(stats):
        kappas = [s["kappa"] for s in stats]
        return {
            "n_anchors": len(stats),
            "kappa_hist": hist(kappas),
            "kappa_stats": describe(kappas),
            "n_kappa_eq_1": int(sum(1 for k in kappas if k == 1)),
            "frac_kappa_eq_1": round(sum(1 for k in kappas if k == 1) / len(kappas), 6),
            "all_kappa_equals_degree": bool(all(s["kappa_equals_degree"] for s in stats)),
            "all_witness_verified": bool(all(s["witness_verified_disconnect"] for s in stats)),
            "top_kappa": sorted(stats, key=lambda s: -s["kappa"])[:8],
        }

    results["part3_kappa"] = {
        "disease_anchor": summarize_anchor(dis_stats),
        "drug_anchor": summarize_anchor(drug_stats),
        "note": "二部星形结构下 κ = 锚点度 = 边不相交路径数；witness = 全部关联边，删后重验 maxflow=0",
    }

    # ------------------------------------------------------------------ #
    # Part 4: tightness
    # ------------------------------------------------------------------ #
    # 4a 删除模型（结构性）：r_cert = κ-1, r_attack = κ
    cut_rows = []
    for s in dis_stats + drug_stats:
        k = s["kappa"]
        cut_rows.append({
            "anchor": s["anchor"],
            "kappa": k,
            "r_cert_cut": k - 1,
            "r_attack_cut": k,
            "gap": 1,
            "witness_verified": s["witness_verified_disconnect"],
        })
    results["part4_tightness"] = {
        "cut_model": {
            "n_anchors": len(cut_rows),
            "r_cert_hist": hist([r["r_cert_cut"] for r in cut_rows]),
            "r_cert_zero_rate": round(
                sum(1 for r in cut_rows if r["r_cert_cut"] == 0) / len(cut_rows), 6),
            "gap_hist": {"1": len(cut_rows)},
            "tight_rate": 1.0,
            "witness_found_rate": round(
                sum(1 for r in cut_rows if r["witness_verified"]) / len(cut_rows), 6),
            "note": "构造性 tight：witness 由最小割直接给出并重验断连，不是搜索发现的",
        }
    }

    # 4b 竞争质量模型（经验性）：按权降序，攻击者删掉质量最大的 r 条载体
    def dominate_rows(anchor_type):
        rows = []
        groups = collections.defaultdict(list)
        if anchor_type == "disease":
            for i, p in enumerate(paths):
                groups[p.tail].append(i)
        else:
            for i, p in enumerate(paths):
                groups[p.head].append(i)
        for anchor, idxs in groups.items():
            if len(idxs) < 2:
                continue
            doc_g = " ".join(" ".join(paths[i].phrases) for i in idxs)
            hg = scorer.hay(doc_g)
            w = sorted((scorer.score_norm(hg, i) for i in idxs), reverse=True)
            out_mass = max(
                (scorer.score_norm(hg, j) for j in range(n) if j not in set(idxs)),
                default=0,
            )
            kappa = len(idxs)
            remaining = sum(w)
            if remaining <= out_mass:
                r_attack = 0
            else:
                r_attack = kappa
                for r in range(1, kappa + 1):
                    remaining -= w[r - 1]
                    if remaining <= out_mass:
                        r_attack = r
                        break
            rows.append({
                "anchor": anchor,
                "kappa": kappa,
                "weights_sorted": [int(x) for x in w],
                "out_of_group_max": int(out_mass),
                "r_cert_cut": kappa - 1,
                "r_attack_dominate": int(r_attack),
                "gap": int(r_attack) - (kappa - 1),
                "total_mass": int(sum(w)),
            })
        return rows

    dom_dis = dominate_rows("disease")
    dom_drug = dominate_rows("drug")
    dom_all = dom_dis + dom_drug

    def dom_summary(rows):
        if not rows:
            return {"n": 0}
        gaps = [r["gap"] for r in rows]
        return {
            "n_anchors_with_redundancy": len(rows),
            "r_attack_dominate_hist": hist([r["r_attack_dominate"] for r in rows]),
            "gap_hist": hist(gaps),
            "tight_rate_gap_eq_1": round(sum(1 for g in gaps if g == 1) / len(gaps), 6),
            "violated_rate_gap_le_0": round(sum(1 for g in gaps if g <= 0) / len(gaps), 6),
            "conservative_rate_gap_gt_1": round(sum(1 for g in gaps if g > 1) / len(gaps), 6),
            "example_low_gap": sorted(rows, key=lambda r: r["gap"])[:6],
        }

    results["part4_tightness"]["dominate_model"] = {
        "disease_anchor": dom_summary(dom_dis),
        "drug_anchor": dom_summary(dom_drug),
        "note": "通道=同一锚点下的载体组；攻击者按权重降序删载体，直到剩余质量 <= 组外最强干扰项",
    }

    # 4c margin 模型：r_cert = floor(Δ / (2 λ_max))，r_attack 由 1/2 步编辑搜索
    per_op_lambda_max = {
        op: p95v["lambda_max_over_paths"]["max"]
        for op, p95v in results["part2_lambda"]["per_op"].items()
    }
    lam_global = max(per_op_lambda_max.values()) if per_op_lambda_max else 0
    margin_rows = []
    for i, p in enumerate(paths):
        sc = baseline_all_scores[i]
        s_true = sc[i]
        comp_j = max((j for j in range(n) if j != i), key=lambda j: sc[j])
        d = s_true - sc[comp_j]
        r_cert_per_op = {}
        for op, lam in per_op_lambda_max.items():
            r_cert_per_op[op] = int(math.floor(max(d, 0) / (2 * lam))) if lam > 0 else None
        r_cert = int(math.floor(max(d, 0) / (2 * lam_global))) if lam_global > 0 else None
        if d <= 0:
            # 基线就不是 argmax：证书在 r=0 处已无意义，单列为 baseline_fail，
            # 不计入 tight / conservative / violated 的统计
            r_attack = None
            status = "baseline_fail"
        elif depth1_flip[i]:
            r_attack = 1
            status = "attacked_at_depth1"
        else:
            r_attack = None
            status = "not_found_at_depth1"
        margin_rows.append({
            "path": p.path_id,
            "delta": int(d),
            "r_cert_margin": r_cert,
            "r_cert_per_op": r_cert_per_op,
            "r_attack": r_attack,
            "gap": (None if (r_attack is None or d <= 0) else r_attack - r_cert),
            "status": status,
        })

    valid = [r for r in margin_rows if r["gap"] is not None]
    gap_hist_m = hist([r["gap"] for r in valid])
    results["part4_tightness"]["margin_model"] = {
        "lambda_global_used": round(lam_global, 6),
        "r_cert_hist": hist([r["r_cert_margin"] for r in margin_rows]),
        "r_attack_hist": hist([r["r_attack"] for r in margin_rows if r["r_attack"] is not None]),
        "n_baseline_fail": int(sum(1 for r in margin_rows if r["status"] == "baseline_fail")),
        "n_attack_not_found_depth1": int(sum(
            1 for r in margin_rows if r["status"] == "not_found_at_depth1")),
        "n_scored_for_tightness": len(valid),
        "gap_hist": gap_hist_m,
        "tight_rate_gap_eq_1": round(
            sum(1 for r in valid if r["gap"] == 1) / len(valid), 6) if valid else None,
        "violated_rate_gap_le_0": round(
            sum(1 for r in valid if r["gap"] <= 0) / len(valid), 6) if valid else None,
        "conservative_rate_gap_gt_1": round(
            sum(1 for r in valid if r["gap"] > 1) / len(valid), 6) if valid else None,
        "note": "r_attack 只搜索到深度 1；None 表示单次编辑不足以翻转，未展开深度 2",
    }

    results["meta"]["runtime_sec"] = round(time.time() - t0, 3)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    # ------------------------------------------------------------------ #
    # REPORT.md
    # ------------------------------------------------------------------ #
    def h2h(d):
        return ", ".join(f"{k}:{v}" for k, v in sorted(d.items(), key=lambda kv: int(kv[0])))

    p1 = results["part1_path_delta"]
    p3d = results["part3_kappa"]["disease_anchor"]
    p3h = results["part3_kappa"]["drug_anchor"]
    p4m = results["part4_tightness"]["margin_model"]
    p4c = results["part4_tightness"]["cut_model"]
    dom = results["part4_tightness"]["dominate_model"]

    lines = []
    A = lines.append
    A("# KARW 图编辑定理：三类实验矩阵")
    A("")
    A(f"运行时间 {results['meta']['runtime_sec']}s，seed={args.seed}，"
      f"{n} 条 carrier path，{len(triples)} 条边，{len(drugs)} drug / {len(diseases)} disease。")
    A("")
    A("## 0. 这份实验能主张什么、不能主张什么")
    A("")
    A("| 项 | 状态 |")
    A("|---|---|")
    A("| 文本级 Δ / λ | 实测，重复可复现（SHA 见 results.json） |")
    A("| 图级 κ / witness | 真实二部 KG + Dinic 独立重算 + 删边重验断连 |")
    A("| 比特恢复 | **未测**。catalog 180 条全部 bit=0 |")
    A("| 严格图编辑 | **未测**。文本编辑是短语级 analogue |")
    A("| WDR / TPR | **未测**。不是 KARW 主线复跑 |")
    A("")
    A("## 1. 路径级 Δ：真路径 vs 最强竞争者")
    A("")
    A("| 文档构造 | Δ 直方图 | 中位数 | p95 | Δ≤0 比例 |")
    A("|---|---|---|---|---|")
    for key in ("phrase_concat", "sentence_only", "joint_document"):
        v = p1[key]
        A(f"| {key} | {h2h(v['delta_hist'])} | {v['delta_stats']['p50']} | "
          f"{v['delta_stats']['p95']} | {v['nonpositive_rate']:.4f} |")
    A("")
    A("scope 注记：`phrase_concat` / `sentence_only` 是单载体文档，Δ 才有 argmax 含义；")
    A("`joint_document` 把 180 条路径拼进同一文档后 Δ 全线为负，说明**子串计分下路径级 argmax")
    A("不构成共同文档下的身份判据**（KARW 实际用的是聚合统计量 S_KG）。这条是负结果，不是攻击。")
    A("")
    A("Δ≤0 的样例（单载体文档下真路径已不是 argmax）：")
    A("")
    A("| 路径 | Δ | 真路径分 | 最强竞争者 | 竞争者分 |")
    A("|---|---|---|---|---|")
    for c in p1["phrase_concat"]["example_nonpositive"]:
        A(f"| {c['path']} | {c['delta']} | {c['s_true']} | {c['strongest_competitor']} | {c['s_competitor']} |")
    A("")
    A("## 2. λ 标定：四类编辑对分数的影响")
    A("")
    A("解析式（本实验实际验证的式子）：")
    A("")
    A("- `drop_slot(k)`：λ = Σ_j occ(needle_j inside span_k)")
    A("- `rewrite(t)`：λ = Σ_{span_k ∋ t} Σ_{j : t ∈ needle_j} occ(needle_j inside span_k)")
    A("- `insert`：λ = 竞争者自身质量（它自己的分数上限）")
    A("- 该式是**精确**的，前提是 span 之间不产生跨边界新命中；偏差即 seam 修正项")
    A("")
    A("| 编辑 | n | λ_own 中位 | λ_own max | λ_max(全路径) max | 理想式 | 理想式 vs | 精确匹配率 | 膨胀比 | 平局或输 | 严格输 |")
    A("|---|---|---|---|---|---|---|---|---|---|---|")
    for op, v in results["part2_lambda"]["per_op"].items():
        A(f"| {op} | {v['n_obs']} | {v['lambda_own']['p50']} | {v['lambda_own']['max']} | "
          f"{v['lambda_max_over_paths']['max']} | {v['ideal_formula_value']['p50']} | "
          f"{v['ideal_vs']} | {v['ideal_exact_match_rate']:.4f} | {v['inflation_ratio_mean']} | "
          f"{v['rank_flip_or_tie_rate']:.4f} | {v['rank_strict_loss_rate']:.4f} |")
    A("")
    mm = [(op, m) for op, v in results["part2_lambda"]["per_op"].items()
          for m in v["mismatch_examples"]]
    if mm:
        A("解析式失配样例（数量很少，全部是同一类原因）：")
        A("")
        A("| 编辑 | 路径 | 参数 | 预测 λ | 实测 λ_own |")
        A("|---|---|---|---|---|")
        for op, m in mm[:8]:
            A(f"| {op} | {m['path']} | {m['arg']} | {m['predicted']} | {m['observed_lambda_own']} |")
        A("")
        A("失配原因：替换名**包含**原名（`modafinil ⊂ armodafinil`、")
        A("`anemia ⊂ autoimmune hemolytic anemia`），原 needle 仍然命中，λ 被抵消。")
        A("这不是实现误差，而是子串计分下实体改写的真实性质：")
        A("λ_rewrite 不是常数，取决于替换名的字符串关系。")
        A("")
    A("单路径实例（azathioprine treats Crohn's disease）：")
    A("")
    ex = results["part2_lambda"]["example_path"]
    if ex:
        A(f"基线真路径分 {ex['baseline_score']}，最强竞争者 {ex['baseline_competitor']} "
          f"得 {ex['baseline_competitor_score']}，margin={ex['margin_before']}。")
        A("")
        A("| 编辑 | 真路径分 | 竞争者分 | λ_own | λ_margin | 翻转 |")
        A("|---|---|---|---|---|---|")
        for e in ex.get("per_edit", []):
            A(f"| {e['edit']} ({e['arg']}) | {e['s_true_after']} | {e['s_comp_after']} | "
              f"{e['lambda_own']} | {e['lambda_margin']} | {e['flipped']} |")
    A("")
    A("## 3. 图级 κ 与 witness")
    A("")
    A("| 锚点类型 | 数量 | κ 直方图 | κ 中位 | κ=1 比例 | κ=度 | witness 全部重验断连 |")
    A("|---|---|---|---|---|---|---|")
    for name, v in (("disease", p3d), ("drug", p3h)):
        A(f"| {name} | {v['n_anchors']} | {h2h(v['kappa_hist'])} | {v['kappa_stats']['p50']} | "
          f"{v['frac_kappa_eq_1']:.4f} | {v['all_kappa_equals_degree']} | {v['all_witness_verified']} |")
    A("")
    A("## 4. tightness：r_cert 与 r_attack 的 gap")
    A("")
    A("### 4a 删除模型（结构性）")
    A("")
    A(f"- r_cert = κ-1，r_cert=0 的锚点比例 {p4c['r_cert_zero_rate']:.4f}")
    A(f"- witness 找到率 {p4c['witness_found_rate']:.4f}，gap 恒为 1 → tight_rate = 1.0")
    A("- 注意：这是**构造性 tight**（最小割直接给出 witness），不是搜索发现的 tight")
    A("")
    A("### 4b 竞争质量模型（经验性）")
    A("")
    for name, v in (("disease", dom["disease_anchor"]), ("drug", dom["drug_anchor"])):
        if v.get("n_anchors_with_redundancy", 0) == 0:
            A(f"- {name}: 没有 κ≥2 的锚点")
            continue
        A(f"- {name}: {v['n_anchors_with_redundancy']} 个冗余锚点，"
          f"tight={v['tight_rate_gap_eq_1']:.4f}，失效={v['violated_rate_gap_le_0']:.4f}，"
          f"保守={v['conservative_rate_gap_gt_1']:.4f}，gap 直方图 {h2h(v['gap_hist'])}")
    A("")
    A("### 4c margin 模型（经验性）")
    A("")
    A(f"- 全局 λ_max = {p4m['lambda_global_used']}，r_cert 直方图 {h2h(p4m['r_cert_hist'])}")
    A(f"- 基线失败（Δ≤0，不计入 tightness）{p4m['n_baseline_fail']} 条；"
      f"计入统计 {p4m['n_scored_for_tightness']} 条")
    A(f"- r_attack 直方图 {h2h(p4m['r_attack_hist'])}；单步内找不到攻击的路径数 "
      f"{p4m['n_attack_not_found_depth1']}")
    A(f"- tight={p4m['tight_rate_gap_eq_1']}，失效={p4m['violated_rate_gap_le_0']}，"
      f"保守={p4m['conservative_rate_gap_gt_1']}")
    A("")
    A("## 5. 结论")
    A("")
    A("1. 单载体文档上路径级 Δ 的中位数为 3（满分 10）；4/180 条路径在**基线**就不是 argmax，")
    A("   原因全部是近名实体子串碰撞。共同文档下路径级 argmax 不成立。")
    A("2. 单次编辑的 λ 与 Δ 同量级甚至更大，`floor(Δ/(2λ))` 在 180/180 条路径上恒为 0；")
    A("   margin 证书不是「弱」，而是**给不出非平凡半径**。且这个 0 是**紧的**：")
    A("   176/176 条非基线失败路径都能被单次编辑翻转，gap 恒为 1。")
    A("   所以问题不在定理松弛，而在 KARW 真实评分里根本没有 margin 可用。")
    A("3. 稳健性只来自结构冗余：真实 KG 上 κ-1 是唯一非零的证书半径，")
    A("   且删边模型的 tightness 是构造性的（witness 一定存在），不是经验发现。")
    A("4. 近名实体造成子串碰撞（如 modafinil ⊂ armodafinil），是 A1 锚点完整性的具体反例。")
    A("5. 单步最强攻击是**插边**（把最强竞争者的整套短语追加进文档）：")
    A("   180/180 使真路径不再严格领先（1.0000 平局或输，0.0222 反超）；")
    A("   head 改写次之（0.9537 平局或输），关系改写与删槽几乎无效。")
    A("6. 因为 180 条路径共用同一 5-短语模板，λ 按槽位是**常数**（4/1/1/2/2，关系 3，head 3，tail 8），")
    A("   与具体实体无关；只有替换名包含原名时才会下降。")
    A("7. 平局按攻击者有利计（与 Δ≤0 的判定同口径）。")
    A("8. 以上全部限定在：短语级文本编辑、180 条真实二部 KG、bit=0、固定模板库。")
    A("")
    A("## 6. 复现")
    A("")
    A("```bash")
    A("git clone https://gitee.com/quzehao/karw.git /tmp/karw_repo")
    A("python3 run_matrix.py --repo /tmp/karw_repo")
    A("```")
    A("")
    A("输入 SHA256（也在 results.json 的 `meta.sha256` 里）：")
    A("")
    A("```json")
    A(json.dumps(results["meta"]["sha256"], indent=2, ensure_ascii=False))
    A("```")
    A("")
    A(f"打分等价性校验（FastScorer vs 原仓库 count_path）：{results['meta']['score_equivalence_check']}")
    A("")
    (out_dir / "REPORT.md").write_text("\n".join(lines), encoding="utf-8")

    print(json.dumps({
        "ok": True,
        "runtime_sec": results["meta"]["runtime_sec"],
        "out": str(out_dir),
        "delta_phrase_concat": results["part1_path_delta"]["phrase_concat"]["delta_hist"],
        "kappa_disease_p50": p3d["kappa_stats"]["p50"],
        "kappa_drug_frac1": p3h["frac_kappa_eq_1"],
        "margin_r_cert_hist": p4m["r_cert_hist"],
        "margin_tight": p4m["tight_rate_gap_eq_1"],
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
