"""SI-6 fit. Whether the protocol is a modulation plan, not whether the network agrees."""

from __future__ import annotations

from app.pharma.network import CLAIMS, CONTEXTS, DIRECTIONS, NODES, READOUTS


def score_fit(payload: dict) -> dict:
    hypothesis = str(payload.get("hypothesis") or "").strip()
    plan = str(payload.get("analysis_plan") or "").lower()
    named = [token for token in ("mapper", "ode", "safety") if token in plan]
    drug = 15 if payload.get("drug_id") else 0
    mechanism = 10 if payload.get("mechanism_claim") in CLAIMS else 0
    node = 10 if payload.get("primary_node") in NODES else 0
    readout = 10 if payload.get("primary_readout") in READOUTS and payload.get("claimed_direction") in DIRECTIONS else 0
    place = 0
    if payload.get("disease") in CONTEXTS:
        place += 6
    if payload.get("species") == "human":
        place += 4
    rigor = 0
    if len(hypothesis) >= 40:
        rigor += 8
    if len(hypothesis) >= 80:
        rigor += 4
    rigor += 4 * len(named)
    if str(payload.get("primary_endpoint") or "").strip():
        rigor += 6
    if str(payload.get("population") or "").strip():
        rigor += 4
    if str(payload.get("comparator") or "").strip():
        rigor += 4
    occupancy = payload.get("dose_occupancy")
    if isinstance(occupancy, (int, float)) and 0.30 <= float(occupancy) <= 0.95:
        rigor += 5
    total = drug + mechanism + node + readout + place + rigor
    required = {
        "title": bool(str(payload.get("title") or "").strip()),
        "drug": bool(payload.get("drug_id")),
        "mechanism": payload.get("mechanism_claim") in CLAIMS,
        "node": payload.get("primary_node") in NODES,
        "readout": payload.get("primary_readout") in READOUTS,
        "direction": payload.get("claimed_direction") in DIRECTIONS,
        "disease": payload.get("disease") in CONTEXTS,
        "hypothesis_length": len(hypothesis) >= 40,
        "three_modules": len(named) == 3,
        "endpoint": bool(str(payload.get("primary_endpoint") or "").strip()),
        "population": bool(str(payload.get("population") or "").strip()),
        "comparator": bool(str(payload.get("comparator") or "").strip()),
    }
    return {
        "total": total,
        "drug": drug,
        "mechanism": mechanism,
        "node": node,
        "readout": readout,
        "place": place,
        "rigor": rigor,
        "required": required,
        "ready": all(required.values()) and total >= 70,
        "meaning_en": "Fit asks whether the registration states a drug, a cytokine node, a direction, and a mapper–ODE–safety plan. It does not ask whether the network agrees.",
        "meaning_fa": "امتیاز می‌پرسد ثبت، دارو، گره سیتوکینی، جهت، و طرح نگاشت–معادله–ایمنی را گفته است یا نه. نمی‌پرسد شبکه با آن موافق است یا نه.",
    }
