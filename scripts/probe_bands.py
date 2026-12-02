"""Print solver components for the panel used to freeze evaluation cases."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.pharma.catalog import DRUGS, PARAMETER_HASH, SNAPSHOT_ID  # noqa: E402
from app.pharma.simulate import evaluate, normalize  # noqa: E402

PANEL = [
    ("tocilizumab", "ra", "block_receptor", "IL6", "signaling", "down"),
    ("tocilizumab", "ra", "block_receptor", "IL6", "ligand_level", "up"),
    ("tocilizumab", "ra", "block_receptor", "IL6", "ligand_level", "down"),
    ("tocilizumab", "ra", "neutralize_ligand", "TNF", "signaling", "down"),
    ("adalimumab", "ra", "neutralize_ligand", "TNF", "signaling", "down"),
    ("adalimumab", "ra", "neutralize_ligand", "IL6", "signaling", "down"),
    ("adalimumab", "psoriasis", "neutralize_ligand", "IL17A", "signaling", "down"),
    ("infliximab", "ibd", "neutralize_ligand", "TNF", "signaling", "down"),
    ("etanercept", "ra", "neutralize_ligand", "TNF", "signaling", "down"),
    ("sarilumab", "ra", "block_receptor", "IL6", "signaling", "down"),
    ("siltuximab", "castleman", "neutralize_ligand", "IL6", "signaling", "down"),
    ("canakinumab", "caps", "neutralize_ligand", "IL1B", "signaling", "down"),
    ("canakinumab", "prior_mi", "neutralize_ligand", "IL6", "signaling", "down"),
    ("anakinra", "ra", "block_receptor", "IL1B", "signaling", "down"),
    ("secukinumab", "psoriasis", "neutralize_ligand", "IL17A", "signaling", "down"),
    ("secukinumab", "asthma", "neutralize_ligand", "IL17A", "signaling", "down"),
    ("ixekizumab", "psoriasis", "neutralize_ligand", "IL17A", "signaling", "down"),
    ("brodalumab", "psoriasis", "block_receptor", "IL17A", "signaling", "down"),
    ("ustekinumab", "psoriasis", "neutralize_ligand", "IL17A", "signaling", "down"),
    ("guselkumab", "psoriasis", "neutralize_ligand", "IL23", "signaling", "down"),
    ("risankizumab", "psoriasis", "neutralize_ligand", "IL23", "signaling", "down"),
    ("dupilumab", "ad", "block_receptor", "IL4", "signaling", "down"),
    ("dupilumab", "asthma", "block_receptor", "IL13", "signaling", "down"),
    ("tralokinumab", "ad", "neutralize_ligand", "IL13", "signaling", "down"),
    ("mepolizumab", "asthma", "neutralize_ligand", "IL5", "signaling", "down"),
    ("benralizumab", "asthma", "block_receptor", "IL5", "signaling", "down"),
    ("tezepelumab", "asthma", "neutralize_ligand", "TSLP", "signaling", "down"),
    ("tezepelumab", "asthma", "neutralize_ligand", "IL4", "signaling", "down"),
    ("anifrolumab", "sle", "block_receptor", "IFNA", "signaling", "down"),
    ("emapalumab", "hlh", "neutralize_ligand", "IFNG", "signaling", "down"),
    ("tofacitinib", "ra", "jak_inhibit", "IL6", "signaling", "down"),
    ("tofacitinib", "ra", "jak_inhibit", "TNF", "ligand_level", "down"),
    ("baricitinib", "ra", "jak_inhibit", "IFNG", "signaling", "down"),
    ("upadacitinib", "ra", "jak_inhibit", "IL6", "signaling", "down"),
    ("ruxolitinib", "mf", "jak_inhibit", "IL6", "signaling", "down"),
    ("filgotinib", "ra", "jak_inhibit", "IL6", "signaling", "down"),
    ("dexamethasone", "ra", "glucocorticoid", "IL6", "signaling", "down"),
    ("dexamethasone", "covid", "glucocorticoid", "IL6", "signaling", "down"),
    ("prednisolone", "ra", "glucocorticoid", "TNF", "signaling", "down"),
    ("methotrexate", "ra", "other", "IL6", "signaling", "down"),
    ("leflunomide", "ra", "other", "IL6", "signaling", "down"),
    ("hydroxychloroquine", "sle", "other", "IFNA", "signaling", "down"),
    ("abatacept", "ra", "costimulation", "IL6", "signaling", "down"),
    ("rituximab", "ra", "bcell", "TNF", "signaling", "down"),
    ("aspirin", "ra", "cox_inhibit", "IL6", "signaling", "down"),
    ("ibuprofen", "ra", "cox_inhibit", "IL6", "signaling", "down"),
    ("celecoxib", "ra", "cox_inhibit", "TNF", "signaling", "down"),
    ("vedolizumab", "ibd", "neutralize_ligand", "TNF", "signaling", "down"),
    ("vedolizumab", "ibd", "trafficking", "TNF", "signaling", "down"),
    ("natalizumab", "ibd", "trafficking", "TNF", "signaling", "down"),
    ("basiliximab", "transplant", "block_receptor", "IL2", "signaling", "down"),
    ("cyclosporine", "transplant", "other", "IL2", "signaling", "down"),
    ("tacrolimus", "transplant", "other", "IFNG", "signaling", "down"),
    ("azathioprine", "ra", "other", "IL6", "signaling", "down"),
    ("sulfasalazine", "ra", "cox_inhibit", "IL6", "signaling", "down"),
]


def main() -> None:
    for drug, disease, claim, node, readout, direction in PANEL:
        body = {
            "title": drug,
            "drug_id": drug,
            "disease": disease,
            "mechanism_claim": claim,
            "primary_node": node,
            "primary_readout": readout,
            "claimed_direction": direction,
            "hypothesis": "x" * 50,
            "analysis_plan": "mapper ode safety",
            "primary_endpoint": "direction",
            "population": "adults",
            "comparator": "baseline",
        }
        payload = normalize(body, DRUGS)
        result = evaluate(payload, DRUGS, snapshot_id=SNAPSHOT_ID, parameter_hash=PARAMETER_HASH)
        print(
            f"{drug:18} {disease:12} {claim:18} {node:6} {readout:12} claim={direction:9} "
            f"sim={result['direction']:9} d={result['delta']:+.3f} rel={result['relation']:12} "
            f"off={int(result['off_target'])} ind={int(result['indication_match'])} src={len(result['sources'])} "
            f"band={result['band']:8} stable={int(result['stable'])}"
        )


if __name__ == "__main__":
    main()
