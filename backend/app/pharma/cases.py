"""Pre-specified protocols. The engine never imports this module."""

from __future__ import annotations


def proto(drug: str, disease: str, claim: str, node: str, readout: str, direction: str, title: str) -> dict:
    return {
        "title": title,
        "drug_id": drug,
        "disease": disease,
        "species": "human",
        "mechanism_claim": claim,
        "primary_node": node,
        "primary_readout": readout,
        "claimed_direction": direction,
        "hypothesis": "The locked protocol states the drug, the cytokine node, and the direction before the occupancy solver runs.",
        "analysis_plan": "mapper, ode, safety",
        "primary_endpoint": f"{node} {readout} {direction}",
        "population": "adults in the named inflammatory context",
        "comparator": "untreated context baseline",
    }


CASES = [
    {"id": "tc-z-il6-signal", "split": "landmark", "expected_band": "high", "rationale": "Tocilizumab blocks IL6R. OPTION (PMID 18358926) is the RA anchor. Signaling falls.", "protocol": proto("tocilizumab", "ra", "block_receptor", "IL6", "signaling", "down", "Tocilizumab IL-6 signal")},
    {"id": "tc-z-il6-ligand-up", "split": "landmark", "expected_band": "high", "rationale": "Receptor blockade lowers IL-6 clearance in the breadboard, so the ligand level rises while signaling falls.", "protocol": proto("tocilizumab", "ra", "block_receptor", "IL6", "ligand_level", "up", "Tocilizumab IL-6 ligand rises")},
    {"id": "ada-tnf", "split": "landmark", "expected_band": "high", "rationale": "Adalimumab is a TNF-alpha inhibitor in ChEMBL and is phase 4 for rheumatoid arthritis.", "protocol": proto("adalimumab", "ra", "neutralize_ligand", "TNF", "signaling", "down", "Adalimumab TNF")},
    {"id": "ada-il6", "split": "landmark", "expected_band": "high", "rationale": "TNF feeds IL-6 in the placed network, so a direct TNF antibody moves IL-6 signaling down one hop.", "protocol": proto("adalimumab", "ra", "neutralize_ligand", "IL6", "signaling", "down", "Adalimumab downstream IL-6")},
    {"id": "cana-caps", "split": "landmark", "expected_band": "high", "rationale": "Canakinumab neutralizes IL-1 beta. CAPS is phase 4 and PMID 19494217.", "protocol": proto("canakinumab", "caps", "neutralize_ligand", "IL1B", "signaling", "down", "Canakinumab CAPS")},
    {"id": "secu-pso", "split": "landmark", "expected_band": "high", "rationale": "Secukinumab neutralizes IL-17A. Psoriasis is phase 4 and PMID 25007392.", "protocol": proto("secukinumab", "psoriasis", "neutralize_ligand", "IL17A", "signaling", "down", "Secukinumab psoriasis")},
    {"id": "dupi-asthma", "split": "landmark", "expected_band": "high", "rationale": "Dupilumab blocks IL4R, which the map extends to IL-13. Asthma is phase 4 and PMID 29782217.", "protocol": proto("dupilumab", "asthma", "block_receptor", "IL13", "signaling", "down", "Dupilumab IL-13")},
    {"id": "tofa-il6", "split": "landmark", "expected_band": "high", "rationale": "Tofacitinib is a JAK inhibitor. IL-6 signaling is JAK-dependent. RA is anchored by PMID 22873531.", "protocol": proto("tofacitinib", "ra", "jak_inhibit", "IL6", "signaling", "down", "Tofacitinib IL-6")},
    {"id": "dex-covid", "split": "landmark", "expected_band": "high", "rationale": "Dexamethasone is a glucocorticoid receptor agonist. RECOVERY (PMID 32678530) places the oxygen-requiring COVID context.", "protocol": proto("dexamethasone", "covid", "glucocorticoid", "IL6", "signaling", "down", "Dexamethasone COVID IL-6")},
    {"id": "uste-il17", "split": "landmark", "expected_band": "high", "rationale": "Ustekinumab neutralizes IL-12 and IL-23. IL-23 drives IL-17A in the psoriasis context. PMID 18486739.", "protocol": proto("ustekinumab", "psoriasis", "neutralize_ligand", "IL17A", "signaling", "down", "Ustekinumab downstream IL-17")},
    {"id": "anif-ifn", "split": "novel", "expected_band": "high", "rationale": "Anifrolumab blocks IFNAR1. SLE is phase 4 and PMID 31851795.", "protocol": proto("anifrolumab", "sle", "block_receptor", "IFNA", "signaling", "down", "Anifrolumab IFN")},
    {"id": "emap-ifng", "split": "novel", "expected_band": "high", "rationale": "Emapalumab neutralizes interferon gamma. HLH is the placed context and PMID 32374962.", "protocol": proto("emapalumab", "hlh", "neutralize_ligand", "IFNG", "signaling", "down", "Emapalumab IFN-gamma")},
    {"id": "cana-cantos", "split": "novel", "expected_band": "high", "rationale": "CANTOS (PMID 28845751) places prior myocardial infarction. IL-1 beta blockade moves IL-6 one hop.", "protocol": proto("canakinumab", "prior_mi", "neutralize_ligand", "IL6", "signaling", "down", "Canakinumab CANTOS IL-6")},
    {"id": "rux-mf", "split": "novel", "expected_band": "high", "rationale": "Ruxolitinib inhibits JAK1/2. Myelofibrosis is anchored by PMID 22375971. IL-6 signaling falls.", "protocol": proto("ruxolitinib", "mf", "jak_inhibit", "IL6", "signaling", "down", "Ruxolitinib myelofibrosis")},
    {"id": "tc-z-ligand-down", "split": "novel", "expected_band": "low", "rationale": "Claiming that tocilizumab lowers the IL-6 ligand contradicts the clearance term.", "protocol": proto("tocilizumab", "ra", "block_receptor", "IL6", "ligand_level", "down", "Tocilizumab ligand claim reversed")},
    {"id": "tc-z-as-tnf", "split": "novel", "expected_band": "low", "rationale": "Tocilizumab is not a TNF antibody. The claim is off-target.", "protocol": proto("tocilizumab", "ra", "neutralize_ligand", "TNF", "signaling", "down", "Tocilizumab claimed as TNF")},
    {"id": "secu-asthma", "split": "novel", "expected_band": "moderate", "rationale": "IL-17A neutralization would lower IL-17A, but asthma is only phase 2 in the placed ChEMBL indications.", "protocol": proto("secukinumab", "asthma", "neutralize_ligand", "IL17A", "signaling", "down", "Secukinumab in asthma")},
    {"id": "vedo-tnf-claim", "split": "novel", "expected_band": "low", "rationale": "Vedolizumab is an integrin antibody (PMID 23964932), not a TNF neutralizer.", "protocol": proto("vedolizumab", "ibd", "neutralize_ligand", "TNF", "signaling", "down", "Vedolizumab claimed as TNF")},
    {"id": "aspirin-il6", "split": "novel", "expected_band": "low", "rationale": "Aspirin is a cyclooxygenase inhibitor. The cytokine coupling is below the direction threshold.", "protocol": proto("aspirin", "ra", "cox_inhibit", "IL6", "signaling", "down", "Aspirin as an IL-6 drug")},
    {"id": "mtx-il6", "split": "novel", "expected_band": "moderate", "rationale": "Methotrexate inhibits DHFR. The IL-6 effect is indirect, so the ceiling is moderate.", "protocol": proto("methotrexate", "ra", "other", "IL6", "signaling", "down", "Methotrexate IL-6")},
    {"id": "aba-il6", "split": "novel", "expected_band": "moderate", "rationale": "Abatacept blocks CD80/CD86 costimulation. IL-6 falls indirectly.", "protocol": proto("abatacept", "ra", "costimulation", "IL6", "signaling", "down", "Abatacept IL-6")},
    {"id": "tofa-tnf-ligand", "split": "novel", "expected_band": "low", "rationale": "A JAK inhibitor is not a TNF-ligand antibody. TNF ligand level stays effectively unchanged.", "protocol": proto("tofacitinib", "ra", "jak_inhibit", "TNF", "ligand_level", "down", "Tofacitinib as a TNF sink")},
    {"id": "ada-il17", "split": "novel", "expected_band": "low", "rationale": "Anti-TNF does not move psoriasis IL-17A enough to count as a direction in this network.", "protocol": proto("adalimumab", "psoriasis", "neutralize_ligand", "IL17A", "signaling", "down", "Adalimumab as an IL-17 drug")},
    {"id": "upa-phase", "split": "novel", "expected_band": "moderate", "rationale": "Upadacitinib suppresses IL-6 signaling, but the placed ChEMBL RA indication is below phase 4 and has no literature anchor.", "protocol": proto("upadacitinib", "ra", "jak_inhibit", "IL6", "signaling", "down", "Upadacitinib without a phase-4 anchor")},
    {"id": "hcq-ifn", "split": "novel", "expected_band": "moderate", "rationale": "Hydroxychloroquine antagonizes TLR7/9. IFN-alpha falls, but the class is not IFNAR blockade.", "protocol": proto("hydroxychloroquine", "sle", "other", "IFNA", "signaling", "down", "Hydroxychloroquine IFN")},
    {"id": "rtx-tnf", "split": "novel", "expected_band": "low", "rationale": "Rituximab binds CD20. TNF signaling does not move.", "protocol": proto("rituximab", "ra", "bcell", "TNF", "signaling", "down", "Rituximab TNF")},
]

LEAVE_ONE_OUT = [
    {"id": "tc-z-il6-signal", "hide_edges": ["tocilizumab:IL6:direct_receptor"]},
    {"id": "ada-il6", "hide_edges": ["adalimumab:TNF:direct_ligand"]},
    {"id": "uste-il17", "hide_edges": ["ustekinumab:IL23:direct_ligand"]},
]

EXAMPLES = [CASES[0]["protocol"], CASES[16]["protocol"]]
