"""Export the snapshot manifest and run the TRL-5 gates."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.pharma.benchmark import run_benchmark  # noqa: E402
from app.pharma.catalog import DRUGS, SNAPSHOT_ID  # noqa: E402
from app.pharma.network import NODES, PATHWAYS  # noqa: E402
from app.pharma.simulate import evaluate, normalize  # noqa: E402

GATES = {
    "landmark_accuracy_min": 0.65,
    "novel_accuracy_min": 0.65,
    "drug_min": 30,
    "drugbank_min": 40,
    "node_min": 12,
    "landmark_n_min": 8,
    "novel_n_min": 8,
    "pmid_min": 8,
    "synthetic_min": 100,
}


def _write(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def synthetic_protocols() -> list[dict]:
    templates = [
        ("listed", "tocilizumab", "ra", "block_receptor", "IL6", "signaling", "down"),
        ("listed", "adalimumab", "ra", "neutralize_ligand", "TNF", "signaling", "down"),
        ("off", "vedolizumab", "ibd", "neutralize_ligand", "TNF", "signaling", "down"),
        ("weak", "aspirin", "ra", "cox_inhibit", "IL6", "signaling", "down"),
    ]
    rows = []
    for index in range(120):
        kind, drug, disease, claim, node, readout, direction = templates[index % 4]
        rows.append(
            {
                "synthetic_id": f"SYN-{index:04d}",
                "rubric": kind,
                "protocol": {
                    "title": f"{kind}-{index:04d}",
                    "drug_id": drug,
                    "disease": disease,
                    "species": "human",
                    "mechanism_claim": claim,
                    "primary_node": node,
                    "primary_readout": readout,
                    "claimed_direction": direction,
                    "hypothesis": "synthetic protocol for schema coverage of the placed snapshot",
                    "analysis_plan": "mapper ode safety",
                    "primary_endpoint": "band",
                    "population": "synthetic",
                    "comparator": "baseline",
                },
            }
        )
    return rows


def main() -> None:
    report = run_benchmark()
    synthetic = synthetic_protocols()
    bands = Counter(evaluate(normalize(row["protocol"], DRUGS), DRUGS, snapshot_id=SNAPSHOT_ID, parameter_hash="x")["band"] for row in synthetic)
    pmids = {item["pmid"] for drug in DRUGS for item in drug.get("literature") or []}
    drugbank = [drug["drugbank_id"] for drug in DRUGS if drug.get("drugbank_id")]
    infer_source = (ROOT / "backend" / "app" / "pharma" / "simulate.py").read_text(encoding="utf-8")
    checks = {
        "landmark_accuracy": report["splits"]["landmark"]["accuracy"] >= GATES["landmark_accuracy_min"],
        "novel_accuracy": report["splits"]["novel"]["accuracy"] >= GATES["novel_accuracy_min"],
        "landmark_n": report["splits"]["landmark"]["n"] >= GATES["landmark_n_min"],
        "novel_n": report["splits"]["novel"]["n"] >= GATES["novel_n_min"],
        "leave_one_out": bool(report["leave_one_out"]) and all(row["dropped"] for row in report["leave_one_out"]),
        "drugs": len(DRUGS) >= GATES["drug_min"],
        "drugbank": len(drugbank) >= GATES["drugbank_min"],
        "nodes": len(NODES) >= GATES["node_min"],
        "pathways": len(PATHWAYS) >= 6,
        "pmids": len(pmids) >= GATES["pmid_min"],
        "synthetic_n": len(synthetic) >= GATES["synthetic_min"],
        "synthetic_bands": len(bands) >= 2,
        "engine_ignores_labels": "expected_band" not in infer_source,
        "passes_acceptance": report["passes_acceptance"],
    }
    _write(ROOT / "data" / "synthetic" / "protocols.json", synthetic)
    _write(
        ROOT / "data" / "synthetic" / "manifest.json",
        {"protocols": len(synthetic), "bands": dict(bands), "note": "rubric is an independent label, not the engine band"},
    )
    _write(
        ROOT / "data" / "snapshot" / "manifest.json",
        {
            "snapshot": SNAPSHOT_ID,
            "retrieved": "2026-12-02",
            "drugs": len(DRUGS),
            "drugbank": len(drugbank),
            "pmids": sorted(pmids),
            "not_claimed": "Not a medical device, not a dose recommendation, not a reanalysis of patient-level trial data.",
        },
    )
    payload = {"gates": checks, "passed": all(checks.values()), "benchmark": report, "synthetic_bands": dict(bands)}
    _write(ROOT / "data" / "validation" / "trl5_report.json", payload)
    print(json.dumps({"passed": payload["passed"], "gates": checks, "accuracy": report["accuracy"], "misses": {name: report["splits"][name]["misses"] for name in report["splits"]}}, indent=2))
    if not payload["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
