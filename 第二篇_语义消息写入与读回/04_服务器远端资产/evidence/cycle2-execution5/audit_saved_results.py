"""Read-only independent verification of cycle2 results; emits aggregates only."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import numpy as np
import spacy


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def joint_positions(observations, references):
    # Separate optimum construction; only positions enter this function.
    states = {0: (0, ())}
    for i, observation in enumerate(observations):
        next_states = {}
        for mask, (distance, pairs) in states.items():
            alternatives = [(mask, (distance, pairs))]
            a, b = observation["anchor_span"]
            for j, reference in enumerate(references):
                span = reference.get("span")
                if span and not mask & (1 << j):
                    c, d = span
                    if a < d and c < b:
                        alternatives.append((mask | (1 << j),
                                             (distance + abs(a+b-c-d), pairs + ((i, j),))))
            for new_mask, value in alternatives:
                next_states[new_mask] = min(value, next_states.get(new_mask, value))
        states = next_states
    return min(states.items(), key=lambda x: (-bin(x[0]).count("1"), x[1]))[1][1]


def q_for(raw, rep, groups, temperature):
    if len(raw) != 2 or any(v is None or any(x is None for x in v) for v in raw):
        return None
    probability = []
    for row in raw:
        value = np.asarray(row, dtype=float)
        if not np.isfinite(value).all():
            return None
        value = np.exp((value - value.max()) / temperature)
        value /= value.sum()
        probability.append(value if rep == "C" else np.asarray([value[g].sum() for g in groups]))
    return (probability[0] + probability[1]) / 2


def predicted(q, threshold):
    if q is None or q.max() < threshold:
        return None
    winners = [i for i in range(4) if abs(q[i] - q.max()) <= 1e-12]
    return winners[0] if len(winners) == 1 else None


def metrics(observations, references, guesses):
    pairs = joint_positions(observations, references)
    located = len(pairs)
    emitted = sum(x is not None for x in guesses)
    correct = sum(guesses[i] is not None and guesses[i] == references[j]["symbol"] for i,j in pairs)
    planned = len(references)
    observations_count = len(observations)
    return {
        "planned": planned, "reference_coverage": sum(bool(r.get("span")) for r in references),
        "observations": observations_count, "located": located, "emitted": emitted,
        "identity_correct": correct, "erasures": observations_count-emitted,
        "localization_precision": located/observations_count if observations_count else 0.0,
        "localization_recall": located/planned if planned else 0.0,
        "localization_f1": 2*located/(observations_count+planned) if observations_count+planned else 0.0,
        "identity_precision": correct/emitted if emitted else 0.0,
        "identity_recall": correct/planned if planned else 0.0,
        "identity_f1": 2*correct/(emitted+planned) if emitted+planned else 0.0,
        "per_class": [{"planned": sum(r["symbol"] == c for r in references),
                      "correct": sum(references[j]["symbol"] == c and guesses[i] == c for i,j in pairs)}
                     for c in range(4)]}


def check_values(expected, observed, context):
    if isinstance(expected, dict):
        for key, value in expected.items():
            check_values(value, observed[key], context + "/" + key)
    elif isinstance(expected, list):
        assert len(expected) == len(observed), context
        for i, (a,b) in enumerate(zip(expected, observed)):
            check_values(a,b,context + "/" + str(i))
    elif isinstance(expected, float):
        assert abs(expected-observed) <= 1e-12, context
    else:
        assert expected == observed, context


def main(out):
    out = Path(out)
    result, seal = read(out/"RESULT.json"), read(out/"PREDICTION_SEAL.json")
    selected = read(out/"SELECTION.json")["selection"]
    frozen = read(out/"FREEZE.json")
    assignments = read(out/"private/ASSIGNMENTS.json")
    mapping = read(out/"SYMBOL_MAP.json")
    bank_ids = sorted({s["template_id"] for d in assignments for s in d["slots"]})
    groups = [[i for i,t in enumerate(bank_ids) if mapping["template_to_symbol"][str(t)]==c]
              for c in "ABCD"]
    code = out/"private/code"
    sys.path[:0] = [str(code/"src/core"), str(code/"scripts")]
    from semantic_cycle2_gpu import references
    nlp = spacy.load(out/"private/spacy_model")
    assert sha(out/"PREDICTION_SEAL.json") == result["prediction_seal_sha256"]
    assert len(result["rows"]) == len(seal["sha256"]) == 18
    assert not seal["reference_labels_loaded"]
    assert not read(out/"SELECTION.json")["readout_used_for_selection"]
    rows_by_key = {}
    raw_rows = {}
    computations, known_predictions_verified = 0, 0
    for row in result["rows"]:
        key = f"d{row['doc_id']:02d}-{row['arm']}-{row['condition']}"
        path = out/"private/predictions"/f"{key}.json"
        assert sha(path) == seal["sha256"][key], "prediction_sha"
        raw = read(path)
        refs = references(out, raw, nlp, assignments)
        origin_sha = frozen.get("prediction_origin", {}).get("source_freeze_sha256", sha(out/"FREEZE.json"))
        assert raw["freeze_sha256"] == origin_sha
        ids = [o["observation_id"] for o in raw["observations"]]
        assert len(ids) == len(set(ids)), "duplicate occurrence identity"
        assert "symbol" not in raw and "refs" not in raw, "unexpected joined labels"
        for rep in ["W","E1","C"]:
            params = selected[rep]
            guesses = [predicted(q_for(o["raw_scores"][rep],rep,groups,params["temperature"]),
                                 params["threshold"]) for o in raw["observations"]]
            recomputed = metrics(raw["observations"],refs,guesses)
            check_values(recomputed,row["diagnostics"][rep],key+"/"+rep)
            computations += 1
            if rep in row.get("known_position", {}):
                for reference, known in zip(refs, row["known_position"][rep]):
                    assert known["true"] == reference["symbol"]
                    if reference.get("span") is None:
                        assert known["predicted"] is None
                        known_predictions_verified += 1
                    else:
                        observations = [o for o in raw["observations"]
                                        if o["anchor_span"] == reference["span"] and
                                        (rep != "E1" or o["lemma"] == reference["lemma"])]
                        if len(observations) == 1:
                            q = q_for(observations[0]["raw_scores"][rep],rep,groups,params["temperature"])
                            assert predicted(q,params["threshold"]) == known["predicted"], "known-position prediction"
                            known_predictions_verified += 1
        if row["arm"] == "positive":
            assert len(refs) == 8
            assert Counter(r["symbol"] for r in refs) == Counter({0:2,1:2,2:2,3:2})
        rows_by_key[key],raw_rows[key] = row,{**raw,"refs":refs}
    for summary in result["summaries"]:
        subset = [r for r in result["rows"] if r["split"]==summary["split"]
                  and r["arm"]=="positive" and r["condition"]==summary["condition"]]
        rep = summary["representation"]
        ds = [r["diagnostics"][rep] for r in subset]
        expected = {"pairs":len(subset), "mean_identity_f1": float(np.mean([d["identity_f1"] for d in ds])),
                    "mean_localization_f1": float(np.mean([d["localization_f1"] for d in ds])),
                    "mean_identity_precision": float(np.mean([d["identity_precision"] for d in ds])),
                    "mean_identity_recall": float(np.mean([d["identity_recall"] for d in ds])),
                    "erasures":sum(d["erasures"] for d in ds),
                    "planned":sum(d["planned"] for d in ds),"observations":sum(d["observations"] for d in ds),
                    "per_class":[{"planned":sum(d["per_class"][c]["planned"] for d in ds),
                                  "correct":sum(d["per_class"][c]["correct"] for d in ds)} for c in range(4)],
                    "reference_coverage":sum(d["reference_coverage"] for d in ds)/sum(d["planned"] for d in ds)}
        known = [x for r in subset for x in r.get("known_position",{}).get(rep,[])]
        if known:
            confusion = [[sum(x["true"]==c and x["predicted"]==p for x in known)
                          for p in [0,1,2,3,None]] for c in range(4)]
            expected["known_position_BA"] = float(np.mean([confusion[c][c]/sum(confusion[c]) for c in range(4)]))
            expected["known_position_confusion_including_erasure"] = confusion
        check_values(expected,summary,"summary")
    # Independent recomputation of frozen dev search, using the separate weights.
    choices = {}
    for rep in ["W","E1","C"]:
        dev = [r for r in raw_rows.values() if r["split"]=="development" and r["arm"]=="positive"]
        temperatures = []
        for temperature in frozen["temperatures"]:
            losses=[]
            for raw in dev:
                match = {j:i for i,j in joint_positions(raw["observations"],raw["refs"])}
                for j, ref in enumerate(raw["refs"]):
                    q = q_for(raw["observations"][match[j]]["raw_scores"][rep],rep,groups,temperature) if j in match else None
                    losses.append(-math.log(max(q[ref["symbol"]] if q is not None else .25,1e-9)))
            temperatures.append((float(np.mean(losses)),temperature))
        t = min(temperatures)[1]
        scores = []
        for threshold in frozen["retain_thresholds"]:
            values = []
            for raw in dev:
                if raw["condition"]=="paraphrase":
                    guesses=[predicted(q_for(o["raw_scores"][rep],rep,groups,t),threshold) for o in raw["observations"]]
                    values.append(metrics(raw["observations"],raw["refs"],guesses)["identity_f1"])
            scores.append((-float(np.mean(values)),threshold))
        choices[rep]={"temperature":t,"threshold":min(scores)[1]}
        check_values(choices[rep],selected[rep],"selection")
    ranking=[]
    for rep in ["C","W","E1"]:
        score=[]
        for condition in ["paraphrase","clean"]:
            score.append(np.mean([r["diagnostics"][rep]["identity_f1"] for r in result["rows"]
                if r["split"]=="development" and r["arm"]=="positive" and r["condition"]==condition]))
        ranking.append((-score[0],-score[1],["C","W","E1"].index(rep),rep))
    assert min(ranking)[-1] == selected["R_star"]
    assert result["paired_contrasts"] == []
    assert all(r["split"]=="development" for r in result["rows"])
    assert not any("CI95" in key for s in result["summaries"] for key in s)
    summary={
        "verified_at":datetime.now(timezone.utc).isoformat(),
        "audit_type":"read-only, no generation/model inference or parameter changes",
        "pass":True,"sealed_versions":18,"row_representation_metrics_recomputed":computations,
        "summaries_recomputed":len(result["summaries"]),"known_BA_and_confusion_recomputed":True,
        "known_predictions_verified_from_sealed_windows_or_missing_reference":known_predictions_verified,
        "dev_temperature_threshold_Rstar_recomputed":True,"prediction_sha_verified":True,
        "missing_references_in_full_denominator":True,"development_only":True,"holdout_n":0,
        "formal_human_G1_G2_G3":"NOT_EVALUATED",
        "result_sha256":sha(out/"RESULT.json"),"selection_sha256":sha(out/"SELECTION.json"),
        "seal_sha256":sha(out/"PREDICTION_SEAL.json")}
    summary["evaluation_freeze_sha256"] = sha(out/"FREEZE.json")
    summary["prediction_source_freeze_sha256"] = frozen.get("prediction_origin", {}).get(
        "source_freeze_sha256", sha(out/"FREEZE.json"))
    assert result["evaluation_freeze_sha256"] == summary["evaluation_freeze_sha256"]
    assert result["prediction_source_freeze_sha256"] == summary["prediction_source_freeze_sha256"]
    print(json.dumps(summary,sort_keys=True,indent=2))


if __name__=="__main__":
    main(sys.argv[1])
