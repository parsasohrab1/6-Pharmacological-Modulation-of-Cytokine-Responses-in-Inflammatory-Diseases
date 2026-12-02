"""PubChem CID and DrugBank registry id for small molecules."""

from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAMES = [
    "tofacitinib",
    "baricitinib",
    "upadacitinib",
    "ruxolitinib",
    "filgotinib",
    "dexamethasone",
    "aspirin",
    "ibuprofen",
    "celecoxib",
    "hydroxychloroquine",
    "leflunomide",
    "methotrexate",
    "prednisolone",
    "prednisone",
    "naproxen",
    "sulfasalazine",
    "azathioprine",
    "cyclosporine",
    "tacrolimus",
]


def get(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "PharmaCytoSim-seed/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode())


def main() -> None:
    path = ROOT / "data" / "upstream" / "wikipedia_ids.json"
    rows = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    for name in NAMES:
        query = urllib.parse.quote(name)
        try:
            cid_payload = get(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{query}/cids/JSON")
            cid = str(cid_payload["IdentifierList"]["CID"][0])
        except Exception as exc:  # noqa: BLE001
            print("CID", name, exc, flush=True)
            continue
        try:
            xref = get(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/xrefs/RegistryID/JSON")
            registry = xref["InformationList"]["Information"][0].get("RegistryID") or []
        except Exception as exc:  # noqa: BLE001
            print("XREF", name, exc, flush=True)
            registry = []
        drugbank = next((item for item in registry if re.fullmatch(r"DB\d{5}", item)), None)
        current = rows.get(name) if isinstance(rows.get(name), dict) else {}
        if current.get("error"):
            current = {}
        current["pubchem_cid"] = current.get("pubchem_cid") or cid
        current["drugbank_id"] = current.get("drugbank_id") or drugbank
        current["wikipedia"] = current.get("wikipedia")
        rows[name] = current
        print(name, current.get("drugbank_id"), cid, flush=True)
        time.sleep(0.25)
    path.write_text(json.dumps(rows, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
