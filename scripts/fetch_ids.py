"""Resolve DrugBank, KEGG, and PubChem identifiers for the ChEMBL cohort."""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHEMBL = [
    "CHEMBL221959", "CHEMBL2105759", "CHEMBL3622821", "CHEMBL1789941", "CHEMBL3301607",
    "CHEMBL384467", "CHEMBL25", "CHEMBL521", "CHEMBL118", "CHEMBL1535", "CHEMBL960",
    "CHEMBL1237022", "CHEMBL1201580", "CHEMBL1201581", "CHEMBL1201572", "CHEMBL1743068",
    "CHEMBL1201835", "CHEMBL2108675", "CHEMBL1201834", "CHEMBL1201570", "CHEMBL2108730",
    "CHEMBL1743034", "CHEMBL2364648", "CHEMBL3990029", "CHEMBL2108429", "CHEMBL1742991",
    "CHEMBL1743087", "CHEMBL2364653", "CHEMBL3989977", "CHEMBL3707229", "CHEMBL1201823",
    "CHEMBL1201576", "CHEMBL1201833", "CHEMBL1201831", "CHEMBL1743070", "CHEMBL1742996",
    "CHEMBL1743081", "CHEMBL1201439", "CHEMBL1201607", "CHEMBL34259", "CHEMBL131",
    "CHEMBL635", "CHEMBL154", "CHEMBL421", "CHEMBL1542", "CHEMBL160", "CHEMBL3989887",
    "CHEMBL2103743", "CHEMBL1795071", "CHEMBL5315119", "CHEMBL1690",
]


def get(url: str) -> bytes:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "PharmaCytoSim-seed/1.0 (research snapshot)", "Accept": "application/sparql-results+json"},
    )
    with urllib.request.urlopen(req, timeout=90) as response:
        return response.read()


def main() -> None:
    values = " ".join(f'"{item}"' for item in CHEMBL)
    query = f"""
SELECT ?chembl ?drugbank ?kegg ?cid ?itemLabel WHERE {{
  VALUES ?chembl {{ {values} }}
  ?item wdt:P592 ?chembl .
  OPTIONAL {{ ?item wdt:P715 ?drugbank }}
  OPTIONAL {{ ?item wdt:P665 ?kegg }}
  OPTIONAL {{ ?item wdt:P662 ?cid }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}
"""
    url = "https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(query)
    data = json.loads(get(url).decode())
    rows = [{key: binding[key]["value"] for key in binding} for binding in data["results"]["bindings"]]
    out = ROOT / "data" / "upstream" / "wikidata_ids.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    print("rows", len(rows))
    for row in sorted(rows, key=lambda item: item.get("itemLabel", "")):
        print(
            row.get("itemLabel"),
            row.get("chembl"),
            row.get("drugbank"),
            row.get("kegg"),
            row.get("cid"),
        )


if __name__ == "__main__":
    main()
