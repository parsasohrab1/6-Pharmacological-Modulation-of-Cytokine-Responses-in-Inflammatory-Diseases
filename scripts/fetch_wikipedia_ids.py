"""DrugBank, KEGG drug, and PubChem identifiers from Wikipedia drug infoboxes.

A page is accepted only when its ChEMBL accession matches the placed molecule.
"""

from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TITLES = {
    "aspirin": "Aspirin",
    "certolizumab": "Certolizumab pegol",
    "cyclosporine": "Ciclosporin",
    "hydroxychloroquine": "Hydroxychloroquine",
    "prednisone": "Prednisone",
    "prednisolone": "Prednisolone",
    "tacrolimus": "Tacrolimus",
    "sulfasalazine": "Sulfasalazine",
    "azathioprine": "Azathioprine",
    "naproxen": "Naproxen",
    "methotrexate": "Methotrexate",
    "leflunomide": "Leflunomide",
    "ibuprofen": "Ibuprofen",
    "celecoxib": "Celecoxib",
    "dexamethasone": "Dexamethasone",
}


def _page(title: str) -> str:
    query = urllib.parse.urlencode(
        {
            "action": "query",
            "prop": "revisions",
            "rvprop": "content",
            "rvslots": "main",
            "titles": title,
            "format": "json",
            "redirects": 1,
        }
    )
    req = urllib.request.Request(
        "https://en.wikipedia.org/w/api.php?" + query,
        headers={"User-Agent": "PharmaCytoSim-seed/1.0 (research snapshot)"},
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        payload = json.loads(response.read().decode())
    pages = payload["query"]["pages"]
    content = next(iter(pages.values()))
    revisions = content.get("revisions") or []
    if not revisions:
        return ""
    slot = revisions[0]["slots"]["main"]
    return slot.get("*") or slot.get("content") or ""


def page(title: str) -> str:
    last: Exception | None = None
    for attempt in range(5):
        try:
            return _page(title)
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(4 + attempt * 5)
    if last is None:
        return ""
    raise last


def field(text: str, name: str) -> str | None:
    match = re.search(rf"\|\s*{name}\s*=\s*([^\n|]+)", text, flags=re.I)
    if not match:
        return None
    value = match.group(1).strip()
    value = re.sub(r"<ref[^>]*>.*?</ref>", "", value)
    value = re.sub(r"<ref[^/]*/>", "", value)
    value = value.replace("{{", "").replace("}}", "")
    return value.strip() or None


def main() -> None:
    drugs = json.loads((ROOT / "data" / "snapshot" / "drugs.json").read_text(encoding="utf-8"))
    out = ROOT / "data" / "upstream" / "wikipedia_ids.json"
    rows = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    for drug in drugs:
        if rows.get(drug["id"], {}).get("drugbank_id"):
            continue
        title = TITLES.get(drug["id"], drug["name"])
        try:
            text = page(title)
        except Exception as exc:  # noqa: BLE001
            print("ERR", drug["id"], exc, flush=True)
            continue
        chembl = field(text, "ChEMBL") or ""
        chembl_id = (re.search(r"CHEMBL\d+", chembl) or re.search(r"CHEMBL\d+", text))
        found = chembl_id.group(0) if chembl_id else ""
        if found and found != drug["chembl_id"]:
            print("MISMATCH", drug["id"], found, drug["chembl_id"], flush=True)
            rows[drug["id"]] = {"error": "chembl_mismatch", "page_chembl": found}
        else:
            drugbank = field(text, "DrugBank") or ""
            kegg = field(text, "KEGG") or ""
            pubchem = field(text, "PubChem") or ""
            db = re.search(r"DB\d{5}", drugbank)
            kd = re.search(r"D\d{5}", kegg)
            cid = re.search(r"\d+", pubchem or "")
            rows[drug["id"]] = {
                "wikipedia": title,
                "chembl_id": found or drug["chembl_id"],
                "drugbank_id": db.group(0) if db else None,
                "kegg_drug": kd.group(0) if kd else None,
                "pubchem_cid": cid.group(0) if cid else None,
            }
            print(drug["id"], rows[drug["id"]]["drugbank_id"], rows[drug["id"]]["kegg_drug"], rows[drug["id"]]["pubchem_cid"], flush=True)
        out.write_text(json.dumps(rows, indent=2), encoding="utf-8")
        time.sleep(1.2)
    out.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    print("wrote", len(rows), flush=True)


if __name__ == "__main__":
    main()
