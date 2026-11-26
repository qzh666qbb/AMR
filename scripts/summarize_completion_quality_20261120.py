"""汇总模型质量代评，单列证据来源，不写入真人答卷或原实验结果。"""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024**2), b""):
            h.update(chunk)
    return h.hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    temp.replace(path)


def rate(k, n):
    from scipy.stats import beta
    return {"numerator": k, "denominator": n, "rate": k / n if n else None,
            "CP95": [float(beta.ppf(.025, k, n-k+1)) if k else 0.,
                     float(beta.ppf(.975, k+1, n-k)) if k < n else 1.] if n else None}


def summarize(root):
    run = root / "completion_20261120"
    source = run / "quality_model_review"
    if not (source / "TERMINAL.json").exists():
        raise RuntimeError("Quality run has not reached a terminal")
    destination = run / "quality_summary"
    tasks = {t["task_id"]: t for t in
             (json.loads(x) for x in (run / "model_tasks.jsonl").read_text().splitlines())}
    records = {}
    normalizations = []
    for p in (source / "responses").glob("*.json"):
        r = json.loads(p.read_text())
        task = tasks[r["task_id"]]
        labels = r.get("labels")
        if r["status"] == "MODEL_REVIEW_INVALID" and r.get("error") == "clean_meaning_must_be_null":
            # clean/v4根本不使用保义字段；保留原回答，只将不适用字段置为空。
            original = json.loads(r["raw_response"]["choices"][0]["message"]["content"])
            labels = {**original, "preserves_meaning": None}
            if not all(k in labels and (type(labels[k]) is bool or labels[k] is None)
                       for k in ("natural", "coherent", "preserves_meaning", "no_AMR_leak")):
                labels = None
            else:
                normalizations.append({"task_id": r["task_id"], "model": r["model"],
                    "response_sha256": sha(p), "field": "preserves_meaning",
                    "reason": "not_applicable_to_clean_or_v4; not part of quality gate"})
        records[r["task_id"], r["model"]] = labels
    models = ["deepseek-flash", "deepseek-v4-pro"]
    item_results = {}
    summary = {}
    for family in ("endpoint", "v4", "normal_null"):
        subset = [t for t in tasks.values() if t["family"] == family]
        family_rows = []
        for task in subset:
            labels = [records.get((task["task_id"], model)) for model in models]
            fields = ["natural", "coherent"]
            if task["payload"].get("kind") == "rewrite":
                fields.append("preserves_meaning")
            if family in ("v4", "normal_null"):
                fields.append("no_AMR_leak")
            verdicts = []
            for label in labels:
                values = [label.get(k) for k in fields] if label else [None]
                verdicts.append("FAIL" if any(v is False for v in values) else
                                "PASS" if all(v is True for v in values) else "UNKNOWN")
            consensus = "FAIL" if "FAIL" in verdicts else "PASS" if verdicts == ["PASS", "PASS"] else "UNKNOWN"
            disagreement = bool(all(labels) and any(labels[0][k] != labels[1][k] for k in fields))
            value = {"task_id": task["task_id"], "family": family,
                "kind": task["payload"].get("kind", "clean"), "consensus": consensus,
                "per_model_verdict": dict(zip(models, verdicts)),
                "field_disagreement": disagreement, "model_labels": dict(zip(models, labels)),
                "human_review": False}
            item_results[task["task_id"]] = value
            family_rows.append(value)
        summary[family] = {"items": len(subset),
            "verdicts": dict(Counter(r["consensus"] for r in family_rows)),
            "model_field_disagreements": sum(r["field_disagreement"] for r in family_rows)}

    ep = root / "independent_endpoint2_runtime"
    packet = json.loads((ep / "private/quality/CONTRACT.json").read_text())
    for name, key in [("BLIND_ITEMS.json", "items_sha256"), ("EVALUATOR_MAPPING.json", "mapping_sha256")]:
        assert sha(ep / "private/quality" / name) == packet[key]
    assert sha(ep / "SELECTIONS_COMPLETE.json") == packet["selection_seal_sha256"]
    mapping = json.loads((ep / "private/quality/EVALUATOR_MAPPING.json").read_text())
    q = {(v["doc_id"], v["candidate_id"]): item_results["endpoint:" + key]["consensus"]
         for key, v in mapping.items()}
    selections = [json.loads(p.read_text()) for p in sorted((ep / "private/selections").glob("*.json"))]
    endpoint_metrics = []
    for role, n in (("pilot", 12), ("main", 60)):
        for arm in ("a", "b", "joint", "pooled"):
            for oracle in ("public", arm):
                for mode in ("none", "label", "score"):
                    for budget in (1, 4, 16):
                        rows = [r for r in selections if (r["role"],r["arm"],r["oracle"],r["mode"],r["budget"])
                                == (role,arm,oracle,mode,budget)]
                        assert len(rows) == n
                        eligible = [r for r in rows if r["clean_detected"][arm] and q[r["doc_id"],None] == "PASS"]
                        escaped = [r for r in eligible if q[r["doc_id"],r["selection"]["selected"]] == "PASS"
                                   and not r["attack_detected"][arm]]
                        proxy = [r for r in eligible if r["clean_detected"]["public"]
                                 and not r["attack_detected"]["public"]
                                 and q[r["doc_id"],r["selection"]["selected"]] == "PASS"]
                        endpoint_metrics.append({"role":role,"arm":arm,"oracle":oracle,"mode":mode,"budget":budget,
                            "model_quality_ASR":rate(len(escaped),len(eligible)),
                            "model_quality_ATR":rate(sum(not r["attack_detected"][arm] for r in proxy),len(proxy))
                                if oracle=="public" else None,
                            "quality_and_clean_detection_over_all_sources":rate(len(eligible),n),
                            "quality_preserving_escape_over_all_sources":rate(len(escaped),n),
                            "unknown_clean_quality":sum(q[r["doc_id"],None]=="UNKNOWN" for r in rows),
                            "unknown_selected_quality":sum(q[r["doc_id"],r["selection"]["selected"]]=="UNKNOWN" for r in rows)})
    clean_summary = []
    for role, n in (("pilot",12),("main",60)):
        for arm in ("a","b","joint","pooled"):
            rows = [r for r in selections if (r["role"],r["arm"],r["oracle"],r["mode"],r["budget"])
                    == (role,arm,"public","none",1)]
            clean_summary.append({"role":role,"arm":arm,"sources":n,
                "model_quality_pass":sum(q[r["doc_id"],None]=="PASS" for r in rows),
                "machine_clean_detected":sum(r["clean_detected"][arm] for r in rows),
                "model_quality_and_detected":sum(q[r["doc_id"],None]=="PASS" and r["clean_detected"][arm] for r in rows)})
    child = root / "multiparser2_runtime"
    attacks = json.loads((child / "private/SELECTED_ATTACKS.json").read_text())
    child_metrics = []
    for role,n in (("pilot",12),("main",60)):
        for oracle in ("public","a"):
            for mode in ("none","label","score"):
                for budget in (1,4,16):
                    rows=[r for r in attacks if (r["role"],r["oracle"],r["mode"],r["budget"])
                          == (role,oracle,mode,budget)]
                    assert len(rows)==n
                    for flow in ("amrlib","amrbart","ensemble"):
                        eligible=[r for r in rows if r["clean_detected"][flow] and
                                  q[r["source_id"]+"-a",None]=="PASS"]
                        escaped=[r for r in eligible if not r["attack_detected"][flow] and
                                 q[r["source_id"]+"-a",r["candidate_id"]]=="PASS"]
                        child_metrics.append({"role":role,"flow":flow,"oracle":oracle,"mode":mode,"budget":budget,
                            "model_quality_ASR":rate(len(escaped),len(eligible)),
                            "quality_preserving_escape_over_all_sources":rate(len(escaped),n)})
    v4 = root / "v4_confirmation5_runtime/experiments/swan_v4_independent_confirmation5"
    linkage=json.loads((v4/"private/HUMAN_LINKAGE.json").read_text())
    v4_model_pass={sid for iid,sid in linkage.items() if item_results["v4:"+iid]["consensus"]=="PASS"}
    qualified={json.loads(p.read_text())["allocation_id"] for p in (v4/"private/documents").glob("*.json")
               if json.loads(p.read_text())["automatic_qualified"]}
    cal=json.loads((v4/"results/CALIBRATION_control.json").read_text())
    hits={name:set() for name in ("baseline","semicolon_all","semicolon_pairs","comma_all","newline_all","space_all")}
    for p in (v4/"results/rows").glob("*positive_source*.json"):
        row=json.loads(p.read_text()); result=row["arms"]["control"]
        if result["status"]=="abstain":continue
        bins=[b for b in cal["word_bins"] if row["word_count"]>=b["min_words"] and
              (b["max_words"] is None or row["word_count"]<=b["max_words"])]
        assert len(bins)==1
        values=cal["bucket_statistics"].get(bins[0]["label"],[])
        if len(values)<cal["min_bucket_size"]:values=cal["global_statistics"]
        p_value=(1+sum(v>=result["statistic"] for v in values))/(len(values)+1)
        if p_value<=.01:hits[row["variant"]].add(row["allocation_id"])
    machine=json.loads((v4/"RESULT.json").read_text())
    for condition,h in hits.items():
        assert len(h)==machine["positive"]["full_denominator_TPR"][condition]["successes"]
    v4_summary={"model_quality_pass_over_all_sources":rate(len(v4_model_pass),250),
        "structurally_qualified":len(qualified),
        "structurally_and_model_qualified":len(qualified & v4_model_pass),
        "model_quality_detection_full_denominator":{c:rate(len(h & v4_model_pass),250) for c,h in hits.items()},
        "computational_gates_unchanged":machine["computational_gates"],
        "formal_human_gate_still_pending":True}
    result={"status":"MODEL_QUALITY_SUMMARIZED","human_review":False,
        "policy":"两次模型答卷均通过才通过；任一明确不通过则否决；缺失或不确定单列",
        "families":summary,"endpoint_clean":clean_summary,"endpoint_metrics":endpoint_metrics,
        "multiparser_metrics":child_metrics,"v4":v4_summary,
        "normal_null_full_sources":800,"normal_null_structurally_available_reviewed":summary["normal_null"]["items"],
        "normal_null_unavailable_sources":800-summary["normal_null"]["items"],
        "original_human_reviews":0,"model_review_does_not_establish_human_valid_ASR":True,
        "nonapplicable_field_normalizations":normalizations}
    save(destination/"RESULT.json",result)
    save(destination/"MODEL_LABELS.json",item_results)
    with (destination/"MODEL_LABELS.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=["task_id","family","kind","consensus","field_disagreement",
            "flash_verdict","pro_verdict","flash_reason","pro_reason","is_human"])
        writer.writeheader()
        for r in item_results.values():
            writer.writerow({k:r[k] for k in ["task_id","family","kind","consensus","field_disagreement"]} |
                {"flash_verdict":r["per_model_verdict"][models[0]],"pro_verdict":r["per_model_verdict"][models[1]],
                 "flash_reason":(r["model_labels"][models[0]] or {}).get("reason",""),
                 "pro_reason":(r["model_labels"][models[1]] or {}).get("reason",""),"is_human":False})
    save(destination/"AUDIT.json",{"review_terminal_sha256":sha(source/"TERMINAL.json"),
        "quality_packet_sha256":packet["items_sha256"],"model_tasks_sha256":sha(run/"model_tasks.jsonl"),
        "results_sha256":sha(destination/"RESULT.json"),"model_labels_sha256":sha(destination/"MODEL_LABELS.json"),
        "code_sha256":sha(Path(__file__)),"original_human_returns_not_modified":True,
        "v4_machine_decisions_replayed_and_counts_equal":True,"all_model_items_retained":len(item_results)==1571})
    save(destination/"TERMINAL.json",{"status":"MODEL_QUALITY_SUMMARIZED","human_review":False,
        "result_sha256":sha(destination/"RESULT.json"),"audit_sha256":sha(destination/"AUDIT.json")})
    print(json.dumps({"families":summary,"endpoint_clean":clean_summary,"v4":v4_summary},ensure_ascii=False))


if __name__=="__main__":
    summarize(Path(sys.argv[1] if len(sys.argv)>1 else "/workspace/swan-elastic-reconstruct"))
