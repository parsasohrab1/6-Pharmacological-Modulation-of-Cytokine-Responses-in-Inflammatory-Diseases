"""Map ChEMBL accessions to DrugBank and PubChem through UniChem."""

from __future__ import annotations

import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHEMBL = {
    "tofacitinib": "CHEMBL221959",
    "baricitinib": "CHEMBL2105759",
    "upadacitinib": "CHEMBL3622821",
    "ruxolitinib": "CHEMBL1789941",
    "filgotinib": "CHEMBL3301607",
    "dexamethasone": "CHEMBL384467",
    "aspirin": "CHEMBL25",
    "ibuprofen": "CHEMBL521",
    "celecoxib": "CHEMBL118",
    "hydroxychloroquine": "CHEMBL1535",
    "leflunomide": "CHEMBL960",
    "tocilizumab": "CHEMBL1237022",
    "adalimumab": "CHEMBL1201580",
    "infliximab": "CHEMBL1201581",
    "etanercept": "CHEMBL1201572",
    "secukinumab": "CHEMBL1743068",
    "ustekinumab": "CHEMBL1201835",
    "dupilumab": "CHEMBL2108675",
    "canakinumab": "CHEMBL1201834",
    "anakinra": "CHEMBL1201570",
    "sarilumab": "CHEMBL2108730",
    "ixekizumab": "CHEMBL1743034",
    "guselkumab": "CHEMBL2364648",
    "risankizumab": "CHEMBL3990029",
    "mepolizumab": "CHEMBL2108429",
    "benralizumab": "CHEMBL1742991",
    "vedolizumab": "CHEMBL1743087",
    "anifrolumab": "CHEMBL2364653",
    "emapalumab": "CHEMBL3989977",
    "tezepelumab": "CHEMBL3707229",
    "abatacept": "CHEMBL1201823",
    "rituximab": "CHEMBL1201576",
    "golimumab": "CHEMBL1201833",
    "certolizumab": "CHEMBL1201831",
    "siltuximab": "CHEMBL1743070",
    "brodalumab": "CHEMBL1742996",
    "tralokinumab": "CHEMBL1743081",
    "basiliximab": "CHEMBL1201439",
    "natalizumab": "CHEMBL1201607",
    "methotrexate": "CHEMBL34259",
    "prednisolone": "CHEMBL131",
    "prednisone": "CHEMBL635",
    "naproxen": "CHEMBL154",
    "sulfasalazine": "CHEMBL421",
    "azathioprine": "CHEMBL1542",
    "cyclosporine": "CHEMBL160",
    "tacrolimus": "CHEMBL3989887",
}


def get(url: str):
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "PharmaCytoSim-seed/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode())
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}


def first(payload) -> str | None:
    if isinstance(payload, list) and payload:
        row = payload[0]
        if isinstance(row, dict):
            return row.get("src_compound_id") or row.get("compound")
    return None


def main() -> None:
    rows = {}
    for name, chembl_id in CHEMBL.items():
        drugbank = get(f"https://www.ebi.ac.uk/unichem/rest/src_compound_id/{chembl_id}/1/2")
        pubchem = get(f"https://www.ebi.ac.uk/unichem/rest/src_compound_id/{chembl_id}/1/22")
        rows[name] = {"chembl_id": chembl_id, "drugbank_id": first(drugbank), "pubchem_cid": first(pubchem), "drugbank_raw": drugbank if not first(drugbank) else None}
        print(name, rows[name]["drugbank_id"], rows[name]["pubchem_cid"])
        time.sleep(0.15)
    out = ROOT / "data" / "upstream" / "unichem_ids.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
