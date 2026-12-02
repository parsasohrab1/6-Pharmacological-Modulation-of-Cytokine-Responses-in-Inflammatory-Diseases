"""Place the ChEMBL cohort, literature anchors, and network into data/snapshot."""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.pharma.network import CONTEXTS, CONTEXT_LABELS, NODES, PARAMS, PATHWAYS, STIMULATION  # noqa: E402

MESH = {
    "Arthritis, Rheumatoid": "ra",
    "Arthritis, Psoriatic": "psa",
    "Psoriasis": "psoriasis",
    "Crohn Disease": "ibd",
    "Colitis, Ulcerative": "ibd",
    "Asthma": "asthma",
    "Dermatitis, Atopic": "ad",
    "Lupus Erythematosus, Systemic": "sle",
    "COVID-19": "covid",
    "Primary Myelofibrosis": "mf",
    "Graft vs Host Disease": "transplant",
    "Graft Rejection": "transplant",
    "Transplantation": "transplant",
    "Kidney Transplantation": "transplant",
    "Castleman Disease": "castleman",
    "Giant Lymph Node Hyperplasia": "castleman",
    "Hemophagocytic Lymphohistiocytosis": "hlh",
    "Lymphohistiocytosis, Hemophagocytic": "hlh",
    "Cryopyrin-Associated Periodic Syndromes": "caps",
    "Muckle-Wells Syndrome": "caps",
    "Familial Cold Autoinflammatory Syndrome": "caps",
    "Cytokine Release Syndrome": "crs",
    "Arthritis, Juvenile": "sjia",
    "Myocardial Infarction": "prior_mi",
    "Atherosclerosis": "prior_mi",
}

RULES = [
    (r"TNF-alpha", "TNF", "direct_ligand", "neutralize_ligand", "TNF"),
    (r"Interleukin-6 receptor", "IL6", "direct_receptor", "block_receptor", "IL6R"),
    (r"Interleukin-6 antagonist", "IL6", "direct_ligand", "neutralize_ligand", "IL6"),
    (r"Interleukin 17A|Interleukin-17A", "IL17A", "direct_ligand", "neutralize_ligand", "IL17A"),
    (r"Interleukin-17 receptor", "IL17A", "direct_receptor", "block_receptor", "IL17RA"),
    (r"Interleukin-12", "IL12", "direct_ligand", "neutralize_ligand", "IL12B"),
    (r"Interleukin-23", "IL23", "direct_ligand", "neutralize_ligand", "IL23A"),
    (r"Interleukin-4 receptor", "IL4", "direct_receptor", "block_receptor", "IL4R"),
    (r"Interleukin-13 inhibitor", "IL13", "direct_ligand", "neutralize_ligand", "IL13"),
    (r"Interleukin-1 beta", "IL1B", "direct_ligand", "neutralize_ligand", "IL1B"),
    (r"Interleukin-1 receptor", "IL1B", "direct_receptor", "block_receptor", "IL1R1"),
    (r"Interleukin-5 receptor", "IL5", "direct_receptor", "block_receptor", "IL5RA"),
    (r"Interleukin-5 inhibitor", "IL5", "direct_ligand", "neutralize_ligand", "IL5"),
    (r"Interferon-alpha/beta receptor", "IFNA", "direct_receptor", "block_receptor", "IFNAR1"),
    (r"Interferon gamma", "IFNG", "direct_ligand", "neutralize_ligand", "IFNG"),
    (r"Thymic stromal lymphopoietin", "TSLP", "direct_ligand", "neutralize_ligand", "TSLP"),
    (r"Interleukin-2 receptor", "IL2", "direct_receptor", "block_receptor", "IL2RA"),
    (r"Janus [Kk]inase|Tyrosine-protein kinase JAK|Tyrosine-protein kinase TYK2", None, "jak", "jak_inhibit", None),
    (r"Glucocorticoid receptor", None, "nuclear_receptor", "glucocorticoid", "NR3C1"),
    (r"Cyclooxygenase", None, "cox", "cox_inhibit", "PTGS"),
    (r"Arachidonate 5-lipoxygenase", None, "lox", "cox_inhibit", "ALOX5"),
    (r"Integrin alpha-4", None, "trafficking", "trafficking", "ITGA4"),
    (r"CD86|CD80", None, "costimulation", "costimulation", None),
    (r"CD20", None, "bcell", "bcell", "MS4A1"),
    (r"Dihydrofolate reductase", None, "antimetabolite", "other", "DHFR"),
    (r"Dihydroorotate", None, "antimetabolite", "other", "DHODH"),
    (r"Toll-like receptor 7", None, "tlr", "other", "TLR7"),
    (r"Toll-like receptor 9", None, "tlr", "other", "TLR9"),
    (r"Cyclophilin", None, "calcineurin", "other", "PPIA"),
    (r"FK506-binding", None, "calcineurin", "other", "FKBP1A"),
    (r"Amidophosphoribosyltransferase", None, "antimetabolite", "other", "PPAT"),
    (r"DNA inhibitor", None, "antimetabolite", "other", "DNA"),
    (r"Ferriprotoporphyrin", None, "other", "other", "heme"),
]

SALT_PARENT = {
    "tofacitinib": "CHEMBL221959",
    "ruxolitinib": "CHEMBL1789941",
    "upadacitinib": "CHEMBL3622821",
    "hydroxychloroquine": "CHEMBL1535",
}


def _read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _phase(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _indications(rows: list[dict]) -> tuple[dict[str, float], list[str]]:
    best: dict[str, float] = {}
    headings = []
    for row in rows:
        heading = row.get("mesh_heading") or ""
        context = MESH.get(heading)
        phase = _phase(row.get("max_phase"))
        if context:
            best[context] = max(best.get(context, 0.0), phase)
        if phase >= 4 and heading and heading not in headings:
            headings.append(heading)
    return best, headings[:16]


def _parse(action: str, target: str | None) -> list[dict]:
    found = []
    for pattern, cytokine, relation, claim, symbol in RULES:
        if re.search(pattern, action or ""):
            found.append(
                {
                    "cytokine": cytokine,
                    "relation": relation,
                    "claim": claim,
                    "target_symbol": symbol,
                    "target_chembl_id": target,
                    "action": action,
                }
            )
    if any(item["target_symbol"] == "IL4R" for item in found):
        found.append(
            {
                "cytokine": "IL13",
                "relation": "direct_receptor",
                "claim": "block_receptor",
                "target_symbol": "IL4R",
                "target_chembl_id": next(item["target_chembl_id"] for item in found if item["target_symbol"] == "IL4R"),
                "action": action,
                "model_extension": "IL4R blockade also covers IL13",
            }
        )
    if re.search(r"CD80", action or ""):
        for item in found:
            if item["relation"] == "costimulation" and item["target_symbol"] is None:
                item["target_symbol"] = "CD80"
    if re.search(r"CD86", action or ""):
        for item in found:
            if item["relation"] == "costimulation" and item["target_symbol"] in {None, "CD80"} and "CD86" in (action or ""):
                item["target_symbol"] = "CD86"
    if re.search(r"beta-1", action or ""):
        for item in found:
            if item["target_symbol"] == "ITGA4":
                item["target_symbol"] = "ITGA4_ITGB1"
    if re.search(r"beta-7", action or ""):
        for item in found:
            if item["relation"] == "trafficking" and item.get("target_symbol") == "ITGA4":
                item["target_symbol"] = "ITGA4_ITGB7"
    jak_symbol = None
    jak_match = re.search(r"JAK[123]|TYK2", action or "")
    if jak_match:
        jak_symbol = jak_match.group(0)
    for item in found:
        if item["relation"] == "jak" and jak_symbol:
            item["target_symbol"] = jak_symbol
        elif item["relation"] == "jak" and item["target_symbol"] is None:
            item["target_symbol"] = "JAK"
    return found


def _safety(edges: list[dict]) -> list[str]:
    flags = []
    claims = {edge["claim"] for edge in edges}
    symbols = {edge.get("target_symbol") for edge in edges}
    cytokines = {edge.get("cytokine") for edge in edges}
    if "TNF" in cytokines and "neutralize_ligand" in claims:
        flags += ["serious_infection", "tb_reactivation", "demyelination_warning", "heart_failure_warning"]
    if "IL6" in cytokines and "block_receptor" in claims:
        flags += ["serious_infection", "gi_perforation", "lipid_increase", "hepatic_enzymes"]
    if "IL6" in cytokines and "neutralize_ligand" in claims:
        flags += ["serious_infection", "lipid_increase"]
    if "IL17A" in cytokines:
        flags += ["candida", "ibd_exacerbation_warning"]
    if "IL4R" in symbols:
        flags += ["conjunctivitis", "helminth_warning"]
    if "IL5" in cytokines or "IL5RA" in symbols:
        flags += ["helminth_warning"]
    if "IFNAR1" in symbols or "IFNG" in cytokines:
        flags += ["serious_infection"]
    if "jak_inhibit" in claims:
        flags += ["serious_infection", "zoster", "mace_warning", "malignancy_warning", "thrombosis_warning"]
    if "glucocorticoid" in claims:
        flags += ["hyperglycemia", "infection", "adrenal_suppression", "osteoporosis"]
    if "cox_inhibit" in claims:
        flags += ["gi_bleed", "renal_risk", "cv_risk"]
    if "ITGA4_ITGB1" in symbols:
        flags += ["pml_warning", "infection"]
    elif "ITGA4_ITGB7" in symbols or "trafficking" in claims:
        flags += ["enteric_infection", "infusion_reaction"]
    if "costimulation" in claims or "bcell" in claims:
        flags += ["serious_infection", "infusion_reaction"]
    if "DHFR" in symbols or "DHODH" in symbols or "PPAT" in symbols:
        flags += ["hepatotoxicity", "cytopenia", "teratogenicity_warning"]
    if "TLR7" in symbols or "TLR9" in symbols:
        flags += ["retinal_toxicity", "cardiomyopathy_warning"]
    if "PPIA" in symbols or "FKBP1A" in symbols:
        flags += ["nephrotoxicity", "infection", "hypertension"]
    ordered = []
    for flag in flags:
        if flag not in ordered:
            ordered.append(flag)
    return ordered


def _pathways(edges: list[dict]) -> list[str]:
    ids = {"hsa04060"}
    claims = {edge["claim"] for edge in edges}
    cytokines = {edge.get("cytokine") for edge in edges}
    if "jak_inhibit" in claims or "IL6" in cytokines or "IFNG" in cytokines:
        ids.add("hsa04630")
    if "TNF" in cytokines:
        ids.add("hsa04668")
        ids.add("hsa04064")
    if "IL17A" in cytokines or "IL23" in cytokines:
        ids.add("hsa04657")
        ids.add("hsa04659")
    if "glucocorticoid" in claims:
        ids.add("hsa04064")
    if cytokines & {"IL4", "IL13", "IL5", "TSLP"}:
        ids.add("hsa04658")
        ids.add("hsa05310")
    if "TNF" in cytokines or "IL6" in cytokines:
        ids.add("hsa05323")
    return sorted(ids)


def _mechanisms(name: str, record: dict, salts: dict) -> list[dict]:
    rows = []
    for item in record.get("mechanisms") or []:
        rows.append(item)
    salt = salts.get(name) or {}
    if not rows:
        rows.extend(salt.get("mechanisms") or [])
    return rows


def _load_seed() -> dict:
    upstream = ROOT / "data" / "upstream"
    upstream.mkdir(parents=True, exist_ok=True)
    src = ROOT / "_seed_preview.json"
    dest = upstream / "chembl_seed.json"
    if src.exists():
        shutil.move(str(src), str(dest)) if not dest.exists() else src.unlink()
    if not dest.exists():
        raise SystemExit("missing data/upstream/chembl_seed.json")
    return _read(dest)


def main() -> None:
    seed = _load_seed()
    salts = _read(ROOT / "data" / "upstream" / "salt_mechanisms.json")
    extra = _read(ROOT / "data" / "upstream" / "extra_indications.json") if (ROOT / "data" / "upstream" / "extra_indications.json").exists() else {}
    wiki_path = ROOT / "data" / "upstream" / "wikipedia_ids.json"
    unichem_path = ROOT / "data" / "upstream" / "unichem_ids.json"
    unichem = _read(wiki_path) if wiki_path.exists() else (_read(unichem_path) if unichem_path.exists() else {})
    literature_rows = _read(ROOT / "data" / "upstream" / "literature.json") if (ROOT / "data" / "upstream" / "literature.json").exists() else []
    by_drug: dict[str, list[dict]] = {}
    for row in literature_rows:
        by_drug.setdefault(row["drug"], []).append(
            {"pmid": row["pmid"], "context": row["context"], "title": row["title"]}
        )

    for name, record in extra.items():
        seed.setdefault(name, {"chembl_id": record["chembl_id"], "pref_name": name.upper(), "type": "Small molecule", "mechanisms": [], "indications": record["indications"]})
        if not seed[name].get("indications"):
            seed[name]["indications"] = record["indications"]

    drugs = []
    for name in sorted(seed):
        record = seed[name]
        if name not in salts and name not in extra and not record.get("mechanisms") and name not in SALT_PARENT:
            pass
        parsed = []
        for mechanism in _mechanisms(name, record, salts):
            parsed.extend(_parse(mechanism.get("mechanism_of_action") or "", mechanism.get("target_chembl_id")))
        # dedupe
        edges = []
        seen = set()
        for item in parsed:
            key = (item["relation"], item.get("cytokine"), item.get("target_symbol"), item["action"])
            if key in seen:
                continue
            seen.add(key)
            edge_id = ":".join([name, item.get("cytokine") or item.get("target_symbol") or item["relation"], item["relation"]])
            edges.append({**item, "id": edge_id})
        if not edges:
            continue
        ident = unichem.get(name) or {}
        if ident.get("error"):
            ident = {}
        sources = ["chembl"]
        if ident.get("drugbank_id"):
            sources.append("drugbank")
        if ident.get("kegg_drug"):
            sources.append("kegg")
        if ident.get("pubchem_cid"):
            sources.append("stitch")
        literature = by_drug.get(name) or []
        if literature:
            sources.append("pmid")
        indications, headings = _indications(record.get("indications") or [])
        drugs.append(
            {
                "id": name,
                "name": (record.get("pref_name") or name).title(),
                "chembl_id": record.get("chembl_id") or ident.get("chembl_id"),
                "drugbank_id": ident.get("drugbank_id"),
                "kegg_drug": ident.get("kegg_drug"),
                "pubchem_cid": ident.get("pubchem_cid"),
                "stitch_cid": ident.get("pubchem_cid"),
                "molecule_type": record.get("type"),
                "sources": sources,
                "indications": indications,
                "phase4_mesh": headings,
                "literature": literature,
                "edges": edges,
                "safety_flags": _safety(edges),
                "kegg_pathways": _pathways(edges),
                "retrieved": "2026-12-02",
            }
        )

    snapshot = ROOT / "data" / "snapshot"
    snapshot.mkdir(parents=True, exist_ok=True)
    (snapshot / "drugs.json").write_text(json.dumps(drugs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (snapshot / "network.json").write_text(
        json.dumps(
            {
                "nodes": NODES,
                "stimulation": [{"source": a, "target": b, "weight": c} for a, b, c in STIMULATION],
                "contexts": CONTEXTS,
                "context_labels": CONTEXT_LABELS,
                "pathways": PATHWAYS,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (snapshot / "params.json").write_text(json.dumps(PARAMS, indent=2) + "\n", encoding="utf-8")
    print("drugs", len(drugs))
    for drug in drugs:
        print(f"{drug['id']:22} {drug['drugbank_id'] or '-':10} src={','.join(drug['sources']):28} ind={sorted(drug['indications'])}")


if __name__ == "__main__":
    main()
