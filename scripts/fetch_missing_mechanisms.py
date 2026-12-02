"""Fill ChEMBL mechanisms that sit on the salt rather than the parent."""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SALTS = {
    "tofacitinib": "CHEMBL2103743",
    "ruxolitinib": "CHEMBL1795071",
    "upadacitinib": "CHEMBL5315119",
    "hydroxychloroquine": "CHEMBL1690",
    "methotrexate": "CHEMBL34259",
    "prednisolone": "CHEMBL131",
    "prednisone": "CHEMBL635",
    "naproxen": "CHEMBL154",
    "sulfasalazine": "CHEMBL421",
    "azathioprine": "CHEMBL1542",
    "cyclosporine": "CHEMBL160",
    "tacrolimus": "CHEMBL3989887",
}


def get(url: str) -> dict:
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "PharmaCytoSim-seed/1.0"})
    with urllib.request.urlopen(req, timeout=40) as response:
        return json.loads(response.read().decode())


def main() -> None:
    rows = {}
    for name, chembl_id in SALTS.items():
        payload = get(f"https://www.ebi.ac.uk/chembl/api/data/mechanism.json?molecule_chembl_id={chembl_id}&limit=20")
        molecule = get(f"https://www.ebi.ac.uk/chembl/api/data/molecule/{chembl_id}.json")
        mechanisms = [
            {
                "mechanism_of_action": item.get("mechanism_of_action"),
                "action_type": item.get("action_type"),
                "target_chembl_id": item.get("target_chembl_id"),
                "direct_interaction": item.get("direct_interaction"),
                "molecule_chembl_id": item.get("molecule_chembl_id"),
                "parent_molecule_chembl_id": item.get("parent_molecule_chembl_id"),
            }
            for item in payload.get("mechanisms") or []
        ]
        rows[name] = {
            "queried_chembl_id": chembl_id,
            "pref_name": molecule.get("pref_name"),
            "parent": (molecule.get("molecule_hierarchy") or {}).get("parent_chembl_id"),
            "mechanisms": mechanisms,
        }
        print(name, molecule.get("pref_name"), [item["mechanism_of_action"] for item in mechanisms])
    out = ROOT / "data" / "upstream" / "salt_mechanisms.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
