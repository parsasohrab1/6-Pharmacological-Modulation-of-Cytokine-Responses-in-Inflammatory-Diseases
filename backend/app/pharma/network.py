"""Cytokine-network breadboard used by the occupancy solver.

Weights are a linear relevant-environment model, not fitted patient trajectories.
"""

from __future__ import annotations

NODES = [
    "TNF",
    "IL1B",
    "IL6",
    "IL10",
    "IL17A",
    "IFNG",
    "CXCL8",
    "IL4",
    "IL13",
    "IL23",
    "IL12",
    "IL5",
    "TSLP",
    "IL2",
    "IFNA",
]

# source, target, weight added to target production per unit of source signal
STIMULATION = [
    ("TNF", "IL6", 0.58),
    ("TNF", "IL1B", 0.22),
    ("TNF", "CXCL8", 0.34),
    ("TNF", "IL17A", 0.14),
    ("IL1B", "IL6", 0.55),
    ("IL1B", "CXCL8", 0.28),
    ("IL1B", "TNF", 0.12),
    ("IL6", "IL10", 0.16),
    ("IL6", "IL17A", 0.10),
    ("IL6", "CXCL8", 0.12),
    ("IL23", "IL17A", 0.70),
    ("IL12", "IFNG", 0.42),
    ("IL17A", "CXCL8", 0.32),
    ("IL17A", "IL6", 0.18),
    ("IL17A", "TNF", 0.10),
    ("IFNG", "TNF", 0.14),
    ("IFNG", "CXCL8", 0.12),
    ("IFNG", "IL12", 0.08),
    ("IL4", "IL13", 0.12),
    ("IL13", "CXCL8", 0.08),
    ("TSLP", "IL4", 0.46),
    ("TSLP", "IL13", 0.46),
    ("TSLP", "IL5", 0.40),
    ("IL10", "TNF", -0.22),
    ("IL10", "IL6", -0.16),
    ("IL10", "IL1B", -0.16),
    ("IFNA", "IL6", 0.10),
    ("IFNA", "CXCL8", 0.08),
]

JAK_SENS = {
    "IL6": 0.85,
    "IFNG": 0.80,
    "IL4": 0.85,
    "IL13": 0.85,
    "IL12": 0.70,
    "IL23": 0.70,
    "IL5": 0.80,
    "IL10": 0.50,
    "TSLP": 0.35,
    "IL2": 0.90,
    "TNF": 0.05,
    "IL1B": 0.05,
    "IL17A": 0.08,
    "CXCL8": 0.10,
    "IFNA": 0.15,
}

GC_SENS = {
    "TNF": 0.55,
    "IL1B": 0.60,
    "IL6": 0.72,
    "CXCL8": 0.65,
    "IFNG": 0.45,
    "IL17A": 0.32,
    "IL4": 0.28,
    "IL13": 0.28,
    "IL10": 0.10,
    "IL23": 0.34,
    "IL12": 0.34,
    "IL5": 0.40,
    "TSLP": 0.30,
    "IL2": 0.40,
    "IFNA": 0.22,
}

CONTEXTS = {
    "ra": {"TNF": 3.0, "IL1B": 2.2, "IL6": 4.0, "IL17A": 1.8, "IL23": 1.6, "IFNG": 1.5, "CXCL8": 2.0, "IL10": 1.3},
    "psa": {"TNF": 2.4, "IL17A": 2.8, "IL23": 2.6, "IL6": 2.2, "IL12": 1.6, "CXCL8": 1.8},
    "psoriasis": {"IL17A": 1.15, "IL23": 4.2, "IL12": 2.2, "TNF": 2.1, "IFNG": 1.7, "IL6": 1.6, "CXCL8": 1.9},
    "ibd": {"TNF": 2.9, "IL23": 2.7, "IL12": 2.1, "IFNG": 2.3, "IL17A": 2.0, "IL6": 1.9, "IL1B": 1.7},
    "asthma": {"IL4": 1.25, "IL13": 1.25, "IL5": 1.2, "TSLP": 3.6, "CXCL8": 1.7, "IL6": 1.3},
    "ad": {"IL4": 3.3, "IL13": 3.6, "TSLP": 2.4, "IL5": 1.5, "IL6": 1.2},
    "sle": {"IFNA": 3.2, "IL6": 2.1, "TNF": 1.7, "IFNG": 1.8, "CXCL8": 1.5},
    "caps": {"IL1B": 4.6, "IL6": 2.6, "TNF": 1.5, "CXCL8": 1.8},
    "covid": {"IL6": 5.6, "CXCL8": 2.9, "TNF": 2.3, "IL1B": 2.1, "IL10": 1.9, "IFNG": 1.7},
    "prior_mi": {"IL1B": 2.8, "IL6": 1.4, "TNF": 1.5, "CXCL8": 1.4},
    "transplant": {"IL2": 2.6, "IFNG": 1.9, "TNF": 1.6},
    "hlh": {"IFNG": 6.0, "IL6": 3.6, "TNF": 2.6, "CXCL8": 2.2},
    "mf": {"IL6": 2.3, "TNF": 1.7, "IFNG": 1.5, "CXCL8": 1.4},
    "crs": {"IFNG": 4.8, "IL6": 7.5, "TNF": 3.8, "IL1B": 2.8, "CXCL8": 3.2},
    "castleman": {"IL6": 5.0, "TNF": 1.4, "CXCL8": 1.6},
    "sjia": {"IL1B": 3.2, "IL6": 4.2, "TNF": 1.8},
}

CONTEXT_LABELS = {
    "ra": {"fa": "آرتریت روماتوئید", "en": "Rheumatoid arthritis"},
    "psa": {"fa": "آرتریت پسوریاتیک", "en": "Psoriatic arthritis"},
    "psoriasis": {"fa": "پسوریازیس", "en": "Psoriasis"},
    "ibd": {"fa": "بیماری التهابی روده", "en": "Inflammatory bowel disease"},
    "asthma": {"fa": "آسم", "en": "Asthma"},
    "ad": {"fa": "درماتیت آتوپیک", "en": "Atopic dermatitis"},
    "sle": {"fa": "لوپوس اریتماتوز سیستمیک", "en": "Systemic lupus erythematosus"},
    "caps": {"fa": "سندرم‌های دوره‌ای کرایوپایرین", "en": "Cryopyrin-associated periodic syndromes"},
    "covid": {"fa": "کووید نیازمند اکسیژن", "en": "Oxygen-requiring COVID-19"},
    "prior_mi": {"fa": "پس از انفارکتوس", "en": "Prior myocardial infarction"},
    "transplant": {"fa": "پیوند", "en": "Transplantation"},
    "hlh": {"fa": "لنفوهیستیوسیتوز هموفاگوسیتیک", "en": "Hemophagocytic lymphohistiocytosis"},
    "mf": {"fa": "میلوفیبروز", "en": "Myelofibrosis"},
    "crs": {"fa": "سندرم آزادسازی سیتوکین", "en": "Cytokine release syndrome"},
    "castleman": {"fa": "بیماری کسلمن", "en": "Castleman disease"},
    "sjia": {"fa": "آرتریت ایدیوپاتیک جوانان سیستمیک", "en": "Systemic juvenile idiopathic arthritis"},
}

PATHWAYS = [
    {"id": "hsa04060", "name": "Cytokine-cytokine receptor interaction"},
    {"id": "hsa04630", "name": "JAK-STAT signaling pathway"},
    {"id": "hsa04668", "name": "TNF signaling pathway"},
    {"id": "hsa04064", "name": "NF-kappa B signaling pathway"},
    {"id": "hsa04657", "name": "IL-17 signaling pathway"},
    {"id": "hsa05323", "name": "Rheumatoid arthritis"},
    {"id": "hsa04659", "name": "Th17 cell differentiation"},
    {"id": "hsa04658", "name": "Th1 and Th2 cell differentiation"},
    {"id": "hsa05321", "name": "Inflammatory bowel disease"},
    {"id": "hsa05310", "name": "Asthma"},
]

PARAMS = {
    "engine": "pharmacytosim-ode",
    "engine_version": "1.0.0",
    "occupancy_antibody": 0.85,
    "occupancy_jak": 0.72,
    "occupancy_glucocorticoid": 0.75,
    "occupancy_cox": 0.80,
    "occupancy_other": 0.65,
    "down_max": -0.20,
    "up_min": 0.20,
    "high_abs": 0.25,
    "hop_abs": 0.25,
    "moderate_abs": 0.12,
    "il6r_clearance": 0.62,
    "receptor_clearance": 0.22,
    "cox_coupling": 0.08,
    "mtx_coupling": 0.48,
    "dhodh_coupling": 0.22,
    "tlr_ifna": 0.50,
    "tlr_il6": 0.12,
    "calcineurin_coupling": 0.42,
    "costim_coupling": 0.55,
    "bcell_coupling": 0.12,
    "azathioprine_coupling": 0.08,
    "basal": 0.45,
    "decay": 1.0,
    "ensemble": [0.85, 1.0, 1.15],
}

DIRECT_CLAIMS = {"neutralize_ligand", "block_receptor", "jak_inhibit", "glucocorticoid"}
CLAIMS = DIRECT_CLAIMS | {"cox_inhibit", "trafficking", "costimulation", "bcell", "other"}
READOUTS = {"signaling", "ligand_level"}
DIRECTIONS = {"down", "up", "unchanged"}
