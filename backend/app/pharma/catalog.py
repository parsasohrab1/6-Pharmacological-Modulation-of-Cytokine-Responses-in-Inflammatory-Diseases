"""Load the placed snapshot. The hash covers drugs, network, and parameters."""

from __future__ import annotations

import json
from pathlib import Path

from app.pharma.network import CONTEXTS, CONTEXT_LABELS, NODES, PARAMS, PATHWAYS, STIMULATION
from app.pharma.simulate import canonical, digest

def _root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "data" / "snapshot" / "drugs.json").exists():
            return parent
    raise FileNotFoundError("placed snapshot not found")


ROOT = _root()
SNAPSHOT = ROOT / "data" / "snapshot"


def _load(name: str):
    return json.loads((SNAPSHOT / name).read_text(encoding="utf-8"))


DRUGS = _load("drugs.json")
DRUG_INDEX = {drug["id"]: drug for drug in DRUGS}
ENGINE = PARAMS["engine"]
ENGINE_VERSION = PARAMS["engine_version"]
PARAMETER_HASH = digest(PARAMS)
SNAPSHOT_ID = digest({"drugs": DRUGS, "stimulation": STIMULATION, "contexts": CONTEXTS, "params": PARAMS})


def public_drug(drug: dict) -> dict:
    return {
        "id": drug["id"],
        "name": drug["name"],
        "chembl_id": drug["chembl_id"],
        "drugbank_id": drug.get("drugbank_id"),
        "kegg_drug": drug.get("kegg_drug"),
        "pubchem_cid": drug.get("pubchem_cid"),
        "stitch_cid": drug.get("stitch_cid"),
        "molecule_type": drug.get("molecule_type"),
        "sources": drug.get("sources"),
        "indications": drug.get("indications"),
        "phase4_mesh": drug.get("phase4_mesh"),
        "literature": drug.get("literature"),
        "edges": drug.get("edges"),
        "safety_flags": drug.get("safety_flags"),
        "kegg_pathways": drug.get("kegg_pathways"),
        "retrieved": drug.get("retrieved"),
    }


def catalog_payload() -> dict:
    return {
        "engine": ENGINE,
        "engine_version": ENGINE_VERSION,
        "prior_snapshot": SNAPSHOT_ID,
        "parameter_hash": PARAMETER_HASH,
        "nodes": NODES,
        "contexts": [{"id": key, **CONTEXT_LABELS[key]} for key in CONTEXTS],
        "pathways": PATHWAYS,
        "drugs": [public_drug(drug) for drug in DRUGS],
        "stimulation": [{"source": source, "target": target, "weight": weight} for source, target, weight in STIMULATION],
    }
