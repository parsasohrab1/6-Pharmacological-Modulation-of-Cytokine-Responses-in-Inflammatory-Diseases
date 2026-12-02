"""Occupancy breadboard for a pre-registered drug-modulation protocol.

The solver applies the drug's mapped pharmacology, then compares that
direction with the claim. It does not read held-out labels.
"""

from __future__ import annotations

import hashlib
import json

from app.pharma.network import (
    CLAIMS,
    CONTEXTS,
    DIRECT_CLAIMS,
    DIRECTIONS,
    GC_SENS,
    JAK_SENS,
    NODES,
    PARAMS,
    READOUTS,
    STIMULATION,
)

STIM = {(source, target): weight for source, target, weight in STIMULATION}


class ProtocolError(ValueError):
    pass


def canonical(payload: object) -> str:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(payload: object) -> str:
    return hashlib.sha256(canonical(payload).encode("utf-8")).hexdigest()


def _index(drugs: list[dict]) -> dict[str, dict]:
    return {drug["id"]: drug for drug in drugs}


def default_occupancy(drug: dict) -> float:
    claims = {edge["claim"] for edge in drug["edges"]}
    if claims & {"neutralize_ligand", "block_receptor"}:
        return float(PARAMS["occupancy_antibody"])
    if "jak_inhibit" in claims:
        return float(PARAMS["occupancy_jak"])
    if "glucocorticoid" in claims:
        return float(PARAMS["occupancy_glucocorticoid"])
    if "cox_inhibit" in claims:
        return float(PARAMS["occupancy_cox"])
    return float(PARAMS["occupancy_other"])


def normalize(body: dict, drugs: list[dict]) -> dict:
    index = _index(drugs)
    drug_id = str(body.get("drug_id") or "").strip()
    if drug_id not in index:
        raise ProtocolError("drug_id is not in the placed snapshot")
    disease = str(body.get("disease") or "").strip()
    if disease not in CONTEXTS:
        raise ProtocolError("disease is not a modeled inflammatory context")
    claim = str(body.get("mechanism_claim") or "").strip()
    if claim not in CLAIMS:
        raise ProtocolError("mechanism_claim is not a supported class")
    node = str(body.get("primary_node") or "").upper().strip()
    if node not in NODES:
        raise ProtocolError("primary_node is not a cytokine node in the network")
    readout = str(body.get("primary_readout") or "").strip()
    if readout not in READOUTS:
        raise ProtocolError("primary_readout must be signaling or ligand_level")
    direction = str(body.get("claimed_direction") or "").strip()
    if direction not in DIRECTIONS:
        raise ProtocolError("claimed_direction must be down, up, or unchanged")
    if body.get("dose_occupancy") in (None, ""):
        occupancy = default_occupancy(index[drug_id])
    else:
        occupancy = float(body["dose_occupancy"])
    if not 0.30 <= occupancy <= 0.95:
        raise ProtocolError("dose_occupancy must sit between 0.30 and 0.95")
    species = str(body.get("species") or "human").strip()
    if species != "human":
        raise ProtocolError("this snapshot is human")
    return {
        "title": str(body.get("title") or "").strip(),
        "drug_id": drug_id,
        "disease": disease,
        "species": species,
        "mechanism_claim": claim,
        "primary_node": node,
        "primary_readout": readout,
        "claimed_direction": direction,
        "dose_occupancy": round(occupancy, 4),
        "hypothesis": str(body.get("hypothesis") or "").strip(),
        "analysis_plan": str(body.get("analysis_plan") or "").strip(),
        "primary_endpoint": str(body.get("primary_endpoint") or "").strip(),
        "population": str(body.get("population") or "").strip(),
        "comparator": str(body.get("comparator") or "").strip(),
    }


def scientific_body(payload: dict) -> dict:
    return {
        "title": payload["title"],
        "drug_id": payload["drug_id"],
        "disease": payload["disease"],
        "species": payload["species"],
        "mechanism_claim": payload["mechanism_claim"],
        "primary_node": payload["primary_node"],
        "primary_readout": payload["primary_readout"],
        "claimed_direction": payload["claimed_direction"],
        "dose_occupancy": payload["dose_occupancy"],
        "hypothesis": payload["hypothesis"],
        "analysis_plan": payload["analysis_plan"],
        "primary_endpoint": payload["primary_endpoint"],
        "population": payload["population"],
        "comparator": payload["comparator"],
    }


def content_hash(payload: dict) -> str:
    return digest(scientific_body(payload))


def _solve(drive: dict[str, float], ligand: dict[str, float], receptor: dict[str, float], prod: dict[str, float], decay_scale: dict[str, float]) -> dict[str, float]:
    order = NODES
    size = len(order)
    matrix = [[0.0 for _ in order] for _ in order]
    rhs = []
    basal = float(PARAMS["basal"])
    decay = float(PARAMS["decay"])
    for row, node in enumerate(order):
        rhs.append(basal * drive.get(node, 1.0) * prod[node])
        gain_diag = ligand[node] * receptor[node]
        matrix[row][row] = decay * decay_scale[node] - STIM.get((node, node), 0.0) * gain_diag
        for col, other in enumerate(order):
            if other == node:
                continue
            matrix[row][col] = -STIM.get((other, node), 0.0) * ligand[other] * receptor[other]
    return dict(zip(order, _eliminate(matrix, rhs), strict=True))


def _eliminate(matrix: list[list[float]], rhs: list[float]) -> list[float]:
    size = len(rhs)
    aug = [row[:] + [rhs[index]] for index, row in enumerate(matrix)]
    for col in range(size):
        pivot = max(range(col, size), key=lambda row: abs(aug[row][col]))
        if abs(aug[pivot][col]) < 1e-12:
            raise ProtocolError("the cytokine network is singular at this occupancy")
        aug[col], aug[pivot] = aug[pivot], aug[col]
        scale = aug[col][col]
        for column in range(col, size + 1):
            aug[col][column] /= scale
        for row in range(size):
            if row == col:
                continue
            factor = aug[row][col]
            for column in range(col, size + 1):
                aug[row][column] -= factor * aug[col][column]
    return [aug[row][size] for row in range(size)]


def _ones() -> dict[str, float]:
    return {node: 1.0 for node in NODES}


def _apply(drug_edges: list[dict], occupancy: float) -> tuple[dict[str, float], dict[str, float], dict[str, float], dict[str, float]]:
    ligand, receptor, prod, decay_scale = _ones(), _ones(), _ones(), _ones()
    claims = {edge["claim"] for edge in drug_edges}
    symbols = {edge.get("target_symbol") for edge in drug_edges}
    if "neutralize_ligand" in claims or "block_receptor" in claims:
        for edge in drug_edges:
            node = edge.get("cytokine")
            if not node:
                continue
            if edge["relation"] == "direct_ligand":
                ligand[node] *= 1.0 - occupancy
            elif edge["relation"] == "direct_receptor":
                receptor[node] *= 1.0 - occupancy
                clearance = float(PARAMS["il6r_clearance"] if node == "IL6" else PARAMS["receptor_clearance"])
                decay_scale[node] *= 1.0 - clearance * occupancy
    if "jak_inhibit" in claims:
        for node, sens in JAK_SENS.items():
            receptor[node] *= 1.0 - occupancy * sens
    if "glucocorticoid" in claims:
        for node, sens in GC_SENS.items():
            prod[node] *= 1.0 - occupancy * sens
    if "cox_inhibit" in claims:
        for node in ("TNF", "IL6", "IL1B", "CXCL8"):
            prod[node] *= 1.0 - occupancy * float(PARAMS["cox_coupling"])
    if "DHFR" in symbols:
        for node in ("IL6", "TNF", "IL1B"):
            prod[node] *= 1.0 - occupancy * float(PARAMS["mtx_coupling"])
    if "DHODH" in symbols:
        for node in ("IL6", "TNF"):
            prod[node] *= 1.0 - occupancy * float(PARAMS["dhodh_coupling"])
    if "TLR7" in symbols or "TLR9" in symbols:
        prod["IFNA"] *= 1.0 - occupancy * float(PARAMS["tlr_ifna"])
        prod["IL6"] *= 1.0 - occupancy * float(PARAMS["tlr_il6"])
    if "PPIA" in symbols or "FKBP1A" in symbols:
        for node in ("IL2", "IFNG"):
            prod[node] *= 1.0 - occupancy * float(PARAMS["calcineurin_coupling"])
    if "costimulation" in claims:
        for node in ("TNF", "IL6", "IFNG", "IL17A"):
            prod[node] *= 1.0 - occupancy * float(PARAMS["costim_coupling"])
    if "bcell" in claims:
        prod["IL6"] *= 1.0 - occupancy * float(PARAMS["bcell_coupling"])
    if "PPAT" in symbols:
        for node in ("IL6", "TNF", "IFNG"):
            prod[node] *= 1.0 - occupancy * float(PARAMS["azathioprine_coupling"])
    return ligand, receptor, prod, decay_scale


def _direction(delta: float) -> str:
    if delta <= float(PARAMS["down_max"]):
        return "down"
    if delta >= float(PARAMS["up_min"]):
        return "up"
    return "unchanged"


def _relation(edges: list[dict], node: str) -> str:
    if any(edge.get("cytokine") == node and edge["relation"] in {"direct_ligand", "direct_receptor"} for edge in edges):
        return "direct"
    if any(edge["claim"] == "jak_inhibit" for edge in edges) and JAK_SENS.get(node, 0.0) >= 0.4:
        return "class_direct"
    if any(edge["claim"] == "glucocorticoid" for edge in edges) and GC_SENS.get(node, 0.0) >= 0.4:
        return "class_direct"
    hit = {edge["cytokine"] for edge in edges if edge.get("cytokine") and edge["relation"] in {"direct_ligand", "direct_receptor"}}
    if any(abs(STIM.get((source, node), 0.0)) >= 0.1 for source in hit):
        return "one_hop"
    return "indirect"


def _indication(drug: dict, disease: str) -> tuple[bool, float | None]:
    phase = drug.get("indications", {}).get(disease)
    if phase is not None and float(phase) >= 4:
        return True, float(phase)
    if any(item["context"] == disease for item in drug.get("literature") or []):
        return True, float(phase) if phase is not None else None
    return False, float(phase) if phase is not None else None


def _band(agreement: bool, off_target: bool, sources: int, indicated: bool, delta: float, relation: str, claim: str) -> str:
    magnitude = abs(delta)
    strong_hop = relation == "one_hop" and magnitude >= float(PARAMS["hop_abs"])
    directish = relation in {"direct", "class_direct"} and magnitude >= float(PARAMS["high_abs"])
    if (
        agreement
        and not off_target
        and sources >= 2
        and indicated
        and claim in DIRECT_CLAIMS
        and (directish or strong_hop)
    ):
        return "high"
    if agreement and not off_target and magnitude >= float(PARAMS["moderate_abs"]):
        return "moderate"
    return "low"


def _score(band: str, delta: float, agreement: bool) -> float:
    magnitude = abs(delta)
    if band == "high":
        return round(80 + min(15.0, magnitude * 30), 1)
    if band == "moderate":
        return round(48 + min(12.0, magnitude * 20), 1)
    return round(12.0 if agreement else 8.0, 1)


def _narrative(payload: dict, drug: dict, result: dict) -> tuple[str, str]:
    flags = ", ".join(result["safety_flags"]) or "none"
    en = (
        f"{drug['name']} is applied to {payload['disease']} through its mapped targets, not through the claimed class alone. "
        f"The {payload['primary_readout']} of {payload['primary_node']} moves {result['direction']} "
        f"({result['delta']:+.0%}) against a claim of {payload['claimed_direction']}. "
        f"Band {result['band']}. Labeled class flags: {flags}. "
        "This is an in-silico breadboard, not a dosing or treatment recommendation."
    )
    fa = (
        f"{drug['name']} روی زمینه {payload['disease']} با هدف‌های نقشه‌شده اعمال می‌شود، نه صرفاً با کلاس ادعاشده. "
        f"خوانش {payload['primary_readout']} برای {payload['primary_node']} به سمت {result['direction']} می‌رود "
        f"({result['delta']:+.0%}) در برابر ادعای {payload['claimed_direction']}. "
        f"نوار {result['band']}. پرچم‌های کلاسی برچسب‌دار: {flags}. "
        "این یک نان محاسباتی است، نه توصیه دوز یا درمان."
    )
    return fa, en


def evaluate(body: dict, drugs: list[dict], *, snapshot_id: str, parameter_hash: str, hide_edges: list[str] | None = None, hide_drugs: list[str] | None = None) -> dict:
    payload = body if {"dose_occupancy", "mechanism_claim", "primary_node"} <= set(body) and body.get("title") is not None else normalize(body, drugs)
    if "hypothesis" not in payload:
        payload = normalize(body, drugs)
    hidden_drugs = set(hide_drugs or [])
    hidden_edges = set(hide_edges or [])
    drug = _index(drugs)[payload["drug_id"]]
    if drug["id"] in hidden_drugs:
        edges: list[dict] = []
    else:
        edges = [edge for edge in drug["edges"] if edge["id"] not in hidden_edges]
    claims = {edge["claim"] for edge in edges}
    off_target = payload["mechanism_claim"] not in claims
    occupancy = float(payload["dose_occupancy"])
    drive = CONTEXTS[payload["disease"]]
    baseline_level = _solve(drive, _ones(), _ones(), _ones(), _ones())
    ligand, receptor, prod, decay_scale = _apply(edges, occupancy)
    treated_level = _solve(drive, ligand, receptor, prod, decay_scale)

    def readout(levels: dict[str, float], lig: dict[str, float], rec: dict[str, float], node: str) -> float:
        if payload["primary_readout"] == "ligand_level":
            return levels[node] * lig[node]
        return levels[node] * lig[node] * rec[node]

    base = readout(baseline_level, _ones(), _ones(), payload["primary_node"])
    treated = readout(treated_level, ligand, receptor, payload["primary_node"])
    delta = 0.0 if base == 0 else (treated - base) / base
    direction = _direction(delta)
    agreement = direction == payload["claimed_direction"]
    relation = _relation(edges, payload["primary_node"])
    indicated, phase = _indication(drug, payload["disease"])
    sources = list(drug.get("sources") or [])
    band = _band(agreement, off_target, len(sources), indicated, delta, relation, payload["mechanism_claim"])
    ensemble = []
    for factor in PARAMS["ensemble"]:
        shifted = min(0.95, max(0.30, occupancy * float(factor)))
        lig, rec, pr, dec = _apply(edges, shifted)
        level = _solve(drive, lig, rec, pr, dec)
        value = readout(level, lig, rec, payload["primary_node"])
        shifted_delta = 0.0 if base == 0 else (value - base) / base
        ensemble.append(_direction(shifted_delta))
    stable = len(set(ensemble)) == 1
    if band == "high" and not stable:
        band = "moderate"
    nodes = []
    for node in NODES:
        signal_base = baseline_level[node]
        signal_treated = treated_level[node] * ligand[node] * receptor[node]
        nodes.append(
            {
                "id": node,
                "baseline": round(baseline_level[node], 4),
                "treated_level": round(treated_level[node] * ligand[node], 4),
                "signaling_delta": round(0.0 if signal_base == 0 else (signal_treated - signal_base) / signal_base, 4),
            }
        )
    result = {
        "band": band,
        "score": _score(band, delta, agreement),
        "direction": direction,
        "delta": round(delta, 4),
        "agreement": agreement,
        "off_target": off_target,
        "indication_match": indicated,
        "indication_phase": phase,
        "sources": sources,
        "relation": relation,
        "stable": stable,
        "ensemble_directions": ensemble,
        "safety_flags": list(drug.get("safety_flags") or []),
        "edges": [
            {
                "id": edge["id"],
                "cytokine": edge.get("cytokine"),
                "relation": edge["relation"],
                "claim": edge["claim"],
                "action": edge["action"],
                "target_chembl_id": edge.get("target_chembl_id"),
            }
            for edge in edges
        ],
        "nodes": nodes,
        "prior_snapshot": snapshot_id,
        "engine_version": PARAMS["engine_version"],
        "parameter_hash": parameter_hash,
    }
    fa, en = _narrative(payload, drug, result)
    result["narrative_fa"] = fa
    result["narrative_en"] = en
    result["narrative_source"] = "template"
    result["result_hash"] = digest(
        {
            "band": result["band"],
            "score": result["score"],
            "delta": result["delta"],
            "direction": result["direction"],
            "off_target": result["off_target"],
            "safety_flags": result["safety_flags"],
            "snapshot": snapshot_id,
        }
    )
    return result


def embed(payload: dict, validation: dict) -> list[float]:
    vector = []
    for node in NODES:
        found = next((item["signaling_delta"] for item in validation["nodes"] if item["id"] == node), 0.0)
        vector.append(float(found))
    vector.append(1.0 if payload["mechanism_claim"] in DIRECT_CLAIMS else 0.0)
    vector.append(float(payload["dose_occupancy"]))
    return [round(value, 4) for value in vector]
