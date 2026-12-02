"""Recovery of the pre-specified directional policy. Not a prospective clinical accuracy."""

from __future__ import annotations

from app.pharma.cases import CASES, LEAVE_ONE_OUT
from app.pharma.catalog import DRUGS, PARAMETER_HASH, SNAPSHOT_ID
from app.pharma.simulate import evaluate


def run_benchmark() -> dict:
    evaluated = []
    for case in CASES:
        scored = evaluate(case["protocol"], DRUGS, snapshot_id=SNAPSHOT_ID, parameter_hash=PARAMETER_HASH)
        evaluated.append(
            {
                "id": case["id"],
                "split": case["split"],
                "expected_band": case["expected_band"],
                "band": scored["band"],
                "score": scored["score"],
                "delta": scored["delta"],
                "direction": scored["direction"],
                "pass": scored["band"] == case["expected_band"],
                "rationale": case["rationale"],
            }
        )
    splits = {}
    for name in ("landmark", "novel"):
        subset = [row for row in evaluated if row["split"] == name]
        misses = [row["id"] for row in subset if not row["pass"]]
        accuracy = round(sum(1 for row in subset if row["pass"]) / len(subset), 3) if subset else 0.0
        splits[name] = {"n": len(subset), "accuracy": accuracy, "misses": misses}
    by_id = {case["id"]: case for case in CASES}
    loo = []
    for item in LEAVE_ONE_OUT:
        case = by_id[item["id"]]
        full = evaluate(case["protocol"], DRUGS, snapshot_id=SNAPSHOT_ID, parameter_hash=PARAMETER_HASH)
        hidden = evaluate(
            case["protocol"],
            DRUGS,
            snapshot_id=SNAPSHOT_ID,
            parameter_hash=PARAMETER_HASH,
            hide_edges=item.get("hide_edges"),
            hide_drugs=item.get("hide_drugs"),
        )
        loo.append(
            {
                "id": item["id"],
                "hidden_edges": item.get("hide_edges") or [],
                "hidden_drugs": item.get("hide_drugs") or [],
                "full_band": full["band"],
                "loo_band": hidden["band"],
                "dropped": hidden["band"] != full["band"] and hidden["score"] < full["score"],
            }
        )
    landmark_ok = splits.get("landmark", {}).get("accuracy", 0) >= 0.65 and splits.get("landmark", {}).get("n", 0) >= 8
    novel_ok = splits.get("novel", {}).get("accuracy", 0) >= 0.65 and splits.get("novel", {}).get("n", 0) >= 8
    return {
        "accuracy": round(sum(1 for row in evaluated if row["pass"]) / len(evaluated), 3) if evaluated else 0.0,
        "passes_acceptance": bool(evaluated) and landmark_ok and novel_ok and bool(loo) and all(row["dropped"] for row in loo),
        "acceptance_threshold": {"landmark": 0.65, "novel": 0.65},
        "splits": splits,
        "leave_one_out": loo,
        "cases": evaluated,
        "what_this_measures_en": "Recovery of a pre-specified direction policy on a literature-placed cytokine network. Not prospective accuracy on a new trial.",
        "what_this_measures_fa": "بازیابی یک سیاست جهت ازپیش‌مشخص روی شبکه سیتوکینی جاگذاری‌شده. دقت آینده‌نگر روی یک کارآزمایی تازه نیست.",
    }
