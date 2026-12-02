"""Indications for molecules that were not in the first ChEMBL pass."""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MOLECULES = {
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
    for name, chembl_id in MOLECULES.items():
        payload = get(f"https://www.ebi.ac.uk/chembl/api/data/drug_indication.json?molecule_chembl_id={chembl_id}&limit=100")
        indications = [
            {
                "mesh_id": item.get("mesh_id"),
                "mesh_heading": item.get("mesh_heading"),
                "efo_id": item.get("efo_id"),
                "efo_term": item.get("efo_term"),
                "max_phase": item.get("max_phase_for_ind"),
            }
            for item in payload.get("drug_indications") or []
        ]
        rows[name] = {"chembl_id": chembl_id, "indications": indications}
        print(name, len(indications))
    out = ROOT / "data" / "upstream" / "extra_indications.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
