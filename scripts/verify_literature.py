"""Keep a literature anchor only when Europe PMC returns the expected title fragment."""

from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CANDIDATES = [
    {"pmid": "32678530", "fragment": "Dexamethasone", "drug": "dexamethasone", "context": "covid", "citation": "RECOVERY Collaborative Group, N Engl J Med 2021."},
    {"pmid": "28845751", "fragment": "Canakinumab", "drug": "canakinumab", "context": "prior_mi", "citation": "Ridker et al., N Engl J Med 2017."},
    {"pmid": "18358926", "fragment": "tocilizumab", "drug": "tocilizumab", "context": "ra", "citation": "Smolen et al., Lancet 2008."},
    {"pmid": "22873531", "fragment": "Tofacitinib", "drug": "tofacitinib", "context": "ra", "citation": "Fleischmann et al., N Engl J Med 2012."},
    {"pmid": "25007392", "fragment": "Secukinumab", "drug": "secukinumab", "context": "psoriasis", "citation": "Langley et al., N Engl J Med 2014."},
    {"pmid": "27690741", "fragment": "Dupilumab", "drug": "dupilumab", "context": "ad", "citation": "Simpson et al., N Engl J Med 2016."},
    {"pmid": "23964932", "fragment": "Vedolizumab", "drug": "vedolizumab", "context": "ibd", "citation": "Feagan et al., N Engl J Med 2013."},
    {"pmid": "31851795", "fragment": "Anifrolumab", "drug": "anifrolumab", "context": "sle", "citation": "Morand et al., N Engl J Med 2020."},
    {"pmid": "35081280", "fragment": "Tofacitinib", "drug": "tofacitinib", "context": "ra", "citation": "Ytterberg et al., N Engl J Med 2022."},
    {"pmid": "22375971", "fragment": "Ruxolitinib", "drug": "ruxolitinib", "context": "mf", "citation": "Verstovsek et al., N Engl J Med 2012."},
    {"pmid": "18486739", "fragment": "Ustekinumab", "drug": "ustekinumab", "context": "psoriasis", "citation": "Leonardi et al., Lancet 2008."},
    {"pmid": "12571861", "fragment": "Adalimumab", "drug": "adalimumab", "context": "ra", "citation": "Weinblatt et al., Arthritis Rheum 2003."},
    {"pmid": "19494217", "fragment": "Canakinumab", "drug": "canakinumab", "context": "caps", "citation": "Lachmann et al., N Engl J Med 2009."},
    {"pmid": "27299809", "fragment": "Ixekizumab", "drug": "ixekizumab", "context": "psoriasis", "citation": "Gordon et al., N Engl J Med 2016."},
    {"pmid": "26422723", "fragment": "Brodalumab", "drug": "brodalumab", "context": "psoriasis", "citation": "Lebwohl et al., N Engl J Med 2015."},
    {"pmid": "33979488", "fragment": "Tezepelumab", "drug": "tezepelumab", "context": "asthma", "citation": "Menzies-Gow et al., N Engl J Med 2021."},
    {"pmid": "32374962", "fragment": "Emapalumab", "drug": "emapalumab", "context": "hlh", "citation": "Locatelli et al., N Engl J Med 2020."},
    {"pmid": "25199059", "fragment": "Mepolizumab", "drug": "mepolizumab", "context": "asthma", "citation": "Ortega et al., N Engl J Med 2014."},
    {"pmid": "28199814", "fragment": "Baricitinib", "drug": "baricitinib", "context": "ra", "citation": "Taylor et al., N Engl J Med 2017."},
    {"pmid": "29782217", "fragment": "Dupilumab", "drug": "dupilumab", "context": "asthma", "citation": "Castro et al., N Engl J Med 2018."},
    {"pmid": "11087881", "fragment": "Infliximab", "drug": "infliximab", "context": "ra", "citation": "Lipsky et al., N Engl J Med 2000."},
    {"pmid": "9250845", "fragment": "etanercept", "drug": "etanercept", "context": "ra", "citation": "Moreland et al., N Engl J Med 1997."},
    {"pmid": "9887164", "fragment": "Etanercept", "drug": "etanercept", "context": "ra", "citation": "Weinblatt et al., N Engl J Med 1999."},
    {"pmid": "18796620", "fragment": "interleukin-6", "drug": "tocilizumab", "context": "ra", "citation": "Nishimoto et al., Blood 2008."},
    {"pmid": "11565517", "fragment": "Tuberculosis", "drug": "infliximab", "context": "ra", "citation": "Keane et al., N Engl J Med 2001."},
    {"pmid": "27609406", "fragment": "Benralizumab", "drug": "benralizumab", "context": "asthma", "citation": "Bleecker et al., Lancet 2016."},
    {"pmid": "16899778", "fragment": "Abatacept", "drug": "abatacept", "context": "ra", "citation": "Kremer et al., Ann Intern Med?."},
]


def title_for(pmid: str) -> str:
    query = urllib.parse.urlencode({"query": f"EXT_ID:{pmid} SRC:MED", "format": "json", "resultType": "lite", "pageSize": 1})
    url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + query
    req = urllib.request.Request(url, headers={"User-Agent": "PharmaCytoSim-seed/1.0"})
    last = ""
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=25) as response:
                payload = json.loads(response.read().decode())
            results = ((payload.get("resultList") or {}).get("result")) or []
            if not results:
                return ""
            return results[0].get("title") or ""
        except Exception as exc:  # noqa: BLE001
            last = str(exc)
            time.sleep(1.5 * (attempt + 1))
    print("TIMEOUT", pmid, last, flush=True)
    return ""


def main() -> None:
    kept = []
    for row in CANDIDATES:
        title = title_for(row["pmid"])
        ok = row["fragment"].lower() in title.lower()
        print(("KEEP" if ok else "DROP"), row["pmid"], title[:140])
        if ok:
            kept.append({**row, "title": title})
    out = ROOT / "data" / "upstream" / "literature.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(kept, indent=2), encoding="utf-8")
    print("kept", len(kept), "of", len(CANDIDATES))


if __name__ == "__main__":
    main()
