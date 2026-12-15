# Prospective locking of pharmacological cytokine-modulation protocols on a ChEMBL-placed inflammatory network

**Manuscript for *European Cytokine Network* (Tech Science Press)**  
**Article type:** Research article  
**Special issue:** Pharmacological Modulation of Cytokine Responses in Inflammatory Diseases  
**Submission portal:** https://ijs.tspsubmission.com/login  
**Author instructions:** https://www.techscience.com/ECN/info/auth_instru  
**APC note:** Under Tech Science Press, ECN is full open access (USD 1,600 after acceptance); there is no subscription author track.

Prepared to the current Tech Science Press instructions for *European Cytokine Network* (English; research-article structure Introduction / Material and Methods / Results / Discussion / Conclusion; abstract 200–400 words without reference citations; 3–10 keywords; Vancouver references; six required declarations; double-blind peer review with a separate title page). From January 2026 the journal is published by Tech Science Press.

**Distinct from sibling ECN manuscripts:** This paper addresses pharmacological modulation of cytokine responses in inflammatory diseases with a drug–target–cytokine map, an occupancy breadboard and prospective protocol locking. It does not address cardiovascular trial evidence chains (CardioCytokineTx), stem-cell fate priors (FateMap), immunometabolic networks, nutrition–cytokine pipelines, or cytokine dialogue completeness.

**Maturity:** maturity level 5 on a reproducible public-data snapshot (ChEMBL mechanisms and indication phases; DrugBank/KEGG cross-identifiers when consistent; PubChem CID; Europe PMC title-token anchors).

---

## Title page (separate upload if required)

**Title**

Prospective locking of pharmacological cytokine-modulation protocols on a ChEMBL-placed inflammatory network

**Authors**

Mohammad Parsa Sohrabi1,* (محمد پارسا سهرابی)

**Affiliations**

1 Independent researcher, Tehran, Iran

**Corresponding author**

Mohammad Parsa Sohrabi  
Independent researcher, Tehran, Iran  
Email: oil.ms.sohrabi@gmail.com

**Conflicts of interest (title page)**

Mohammad Parsa Sohrabi is developing the PharmaCytoSim software described in this article, including a possible organisational licence. No other conflict of interest is declared.

**Word counts**

Abstract: 278 words. Main text (Introduction through Conclusion): approximately 4,200 words.

---

## Abstract

Pharmacological programmes that claim to modulate a cytokine often fail when the claimed mechanism, the inflammatory context and the measured readout are not written down before the analysis begins. We describe PharmaCytoSim, a software system in which the stored object is a prospective pharmacological modulation protocol: the drug, the mechanism claim, the cytokine node, the readout (signalling or ligand level), the claimed direction, the disease context, and the analysis plan. Locking a protocol creates a versioned identifier and a SHA-256 digest of the scientific body that excludes the later band and score. The same protocol is then scored on a literature-placed cytokine network whose drugs carry ChEMBL mechanisms and indication phases, DrugBank and KEGG identifiers when they match the same molecule, PubChem compound identifiers as chemical keys, and Europe PMC title-token literature anchors. A linear occupancy breadboard moves signalling and, where receptor blockade reduces ligand clearance, ligand level. A written policy then assigns a high, moderate or low band from class match, source diversity, phase or literature context, effect size and direction. On ten landmark protocols and sixteen novel protocols written to the same rules, the software recovered the pre-specified band in every case (accuracy 1.00; acceptance floor 0.65). Hiding the decisive drug–cytokine edge moved three leave-one-out cases out of the high band. The system is an aid to protocol design and map auditing. It is not a medical device, does not recommend a dose, and does not claim prospective clinical accuracy on a new trial.

**Keywords:** cytokine; pharmacological modulation; inflammatory disease; ChEMBL; protocol pre-registration; occupancy model

---

## Introduction

Cytokine-targeted drugs have changed several inflammatory diseases, but the translational path from a mechanism diagram to a credible human claim remains uneven. Neutralising tumour necrosis factor (TNF) transforms rheumatoid arthritis and related indications for many patients, yet the same cytokine class failed as a heart-failure strategy [1,2]. Interleukin-1 beta (IL-1β) blockade is decisive in cryopyrin-associated periodic syndromes and has cardiovascular outcome evidence in secondary prevention [3,4]. Interleukin-6 receptor blockade lowers signalling while raising circulating ligand through reduced clearance, a pharmacokinetic nuance that is easy to misstate if the protocol names the wrong readout [5]. Janus kinase (JAK) inhibitors compress several cytokine axes at once [6]. Glucocorticoids remain blunt but still decisive in selected hyperinflammatory settings [7]. Integrin blockade, B-cell depletion and cyclooxygenase inhibition sit nearby in the formulary and are frequently mis-claimed as direct cytokine antibodies when they are not [8].

What is often missing is not another pathway cartoon. It is a citable object that states, before a wet-lab or secondary analysis is finished, which drug is being used, which cytokine node is claimed, which readout is being scored, in which inflammatory context, and in which direction. Trial registries record interventions after a protocol exists. Knowledgebases such as ChEMBL record mechanisms and indication phases for medicinal chemistry use [9]. Neither asks an investigator to lock a modulation claim and then show how that claim sits on a transparent, versioned map.

This article reports PharmaCytoSim, a maturity level 5 software system built for the special-issue theme of pharmacological modulation of cytokine responses in inflammatory diseases. The registered object is the modulation protocol. The score is a written policy over a ChEMBL-placed drug–cytokine network and a linear occupancy breadboard. A separate design score asks only whether the protocol text is complete for that special-issue theme. We then test whether the software recovers pre-specified bands on landmark and novel protocols, including what happens when the decisive map edge is hidden.

The paper is deliberately distinct from sibling European Cytokine Network manuscripts in this product family. It is not a cardiovascular trial-evidence registry, not a stem-cell fate prior, not an immunometabolic network paper, not a nutrition–cytokine pipeline, and not a cytokine-dialogue completeness score. The claim here is pharmacological map fidelity for inflammatory modulation protocols.

## Material and Methods

### Software

PharmaCytoSim version 1.0.0 was implemented in Python 3 (Python Software Foundation, Wilmington, DE, USA) with FastAPI 0.115.6 and Uvicorn 0.34.0. The browser interface uses Next.js and React. A local run uses SQLite and an in-memory graph. Docker can attach PostgreSQL, Redis, Neo4j and a Celery queue; the acceptance run reported here uses the inline path. Source code, the placed snapshot and the acceptance cases are deposited with the public repository [10].

During preparation of this manuscript, a large language model was used to draft prose from the implemented software and the cited literature. The model was not used to invent measurements, to fabricate references, or to replace the deterministic occupancy solver. Numerical results were exported from the software.

### Public snapshot

The drug map was built from public medicinal-chemistry and bibliographic sources retrieved into a frozen snapshot (retrieved 2 December 2026; snapshot digest `c28a5de453c601cb4edf100ac546d7b0db99888817cd8082d49320840c8bae5e`). Mechanisms and indication phases came from ChEMBL [9]. DrugBank and KEGG Drug identifiers were attached from Wikipedia infoboxes only when the ChEMBL page matched the placed molecule. PubChem compound identifiers were stored as chemical keys compatible with STITCH-style linkage. Literature anchors were Europe PMC records whose titles contained the required tokens for the named drug and context. The committed snapshot contains 47 drugs, 46 DrugBank accessions, 15 cytokine nodes, 10 pathway identifiers used as public anchors, and 19 verified PubMed identifiers. The snapshot is not a reanalysis of patient-level matrices.

### What is registered

A protocol names a title, a drug in the snapshot, a disease context, a mechanism claim class, a primary cytokine node, a primary readout (`signaling` or `ligand_level`), a claimed direction (`down`, `up` or `unchanged`), a hypothesis, an analysis plan, a primary endpoint, a population and a comparator. Optional occupancy sits between 0.30 and 0.95; otherwise a class default is used. Identity fields are stored separately from the scientific body. Locking creates a `PCS` identifier, a version and a SHA-256 digest of the scientific body. The digest is computed before scoring and does not include the band or the numeric score.

### Occupancy breadboard

The solver is a linear occupancy breadboard, not a physiologically based pharmacokinetic model. Context baselines set cytokine production for rheumatoid arthritis, psoriasis, inflammatory bowel disease, asthma, systemic lupus erythematosus, cryopyrin-associated periodic syndromes, oxygen-requiring COVID-19, prior myocardial infarction, hemophagocytic lymphohistiocytosis, myelofibrosis and related inflammatory settings. Stimulation edges couple nodes (for example TNF to interleukin-6). Antibody and receptor claims reduce the corresponding signalling term. Interleukin-6 receptor blockade additionally reduces ligand clearance inside the breadboard, so ligand level can rise while signalling falls. JAK inhibition scales JAK-sensitive nodes. Glucocorticoid agonism scales glucocorticoid-sensitive nodes. Off-target claims that do not match mapped pharmacology leave the readout effectively unchanged. Direction thresholds are fixed in the parameter file. The engine never imports the held-out expected-band table.

### Band policy

A high band requires a mapped claim class among ligand neutralisation, receptor blockade, JAK inhibition or glucocorticoid agonism; at least two independent source tags; a phase-4 ChEMBL indication in the claimed context or a verified literature anchor; a simulated absolute effect of at least 0.25 in the claimed direction; and a direct, class-direct or one-hop downstream link of sufficient weight. A moderate band is used when direction agrees and the absolute effect is at least 0.12 but the case is indirect, below phase 4 without an anchor, or outside those four classes. A low band is used when direction disagrees, the claim is off-target, or the effect stays under 0.12. Leave-one-out evaluation hides a named edge and re-scores; a successful sensitivity result is a drop in band or score.

### Acceptance cases

Ten landmark protocols and sixteen novel protocols were written before scoring and stored separately from the engine. Landmark cases include tocilizumab signalling and ligand-rise claims in rheumatoid arthritis, adalimumab on TNF and downstream interleukin-6, canakinumab in cryopyrin-associated periodic syndromes, secukinumab in psoriasis, dupilumab on interleukin-13 in asthma, tofacitinib on interleukin-6, dexamethasone in oxygen-requiring COVID-19, and ustekinumab-driven downstream interleukin-17A [3,5–8,11–15]. Novel cases include anifrolumab, emapalumab, canakinumab after prior myocardial infarction, ruxolitinib, reversed ligand claims, off-target antibody claims, phase-limited contexts, integrin and B-cell mis-claims, and indirect small-molecule couplings [4,8,16–18]. The acceptance floor was 0.65 accuracy on each split with at least eight cases per split, all listed leave-one-out drops, and an engine source that does not contain `expected_band`.

### Design score

A separate SI-6 design score asks whether the locked text names the plan, drug, node, direction, population, comparator, endpoint, and the tokens mapper, ode and safety. Network agreement is scored separately and is not mixed into that design rubric.

## Results

### Snapshot contents

The frozen public snapshot used for all numbers below contains 47 placed drugs and 46 DrugBank accessions spanning monoclonal antibodies, JAK inhibitors, glucocorticoids and neighbouring inflammatory drugs. Fifteen cytokine nodes and ten public pathway identifiers are available to the mapper. Nineteen PubMed identifiers survived title-token verification through Europe PMC. Re-running the acceptance script regenerated the same gate booleans.

### Band recovery

On the ten landmark protocols the recovered band matched the pre-specified band in every case (accuracy 1.00; n = 10). On the sixteen novel protocols the recovered band again matched in every case (accuracy 1.00; n = 16). Both splits therefore clear the acceptance floor of 0.65. Overall accuracy across 26 protocols was 1.00. Figure 1 summarises split-level recovery. Figure 2 shows per-protocol policy scores coloured by recovered band: high-band landmark antibodies and JAK or glucocorticoid claims cluster near the top of the score range, while reversed, off-target and weakly coupled claims sit in the low band.

**Figure 1.** Band recovery accuracy on landmark and novel protocol splits. The dashed line marks the acceptance floor of 0.65. Source: reproducible PharmaCytoSim acceptance export; public ChEMBL-placed snapshot.

**Figure 2.** Per-protocol policy scores for all 26 acceptance cases, coloured by recovered band (high, moderate, low). Case identifiers match the deposited `cases.py` table.

### Leave-one-out sensitivity

Hiding the tocilizumab–interleukin-6 receptor edge moved that protocol from high to low. Hiding the adalimumab–TNF edge moved the downstream interleukin-6 claim from high to low. Hiding the ustekinumab–interleukin-23 edge moved the downstream interleukin-17A claim from high to low. All three listed leave-one-out cases therefore dropped (Figure 3).

**Figure 3.** Leave-one-out edge hiding. Full-map bands versus bands after the named drug–cytokine edge is removed for three high-band protocols.

### Worked mechanistic contrasts

Tocilizumab claimed as an interleukin-6 signalling decrease in rheumatoid arthritis recovered a high band with a negative signalling delta, consistent with receptor blockade and the OPTION-era rheumatoid arthritis literature anchor [5]. The same drug claimed as an interleukin-6 ligand decrease recovered a low band, because the breadboard clearance term moves ligand upward. Adalimumab claimed as a TNF decrease recovered a high band; the same antibody claimed as an interleukin-17A psoriasis drug recovered a low band because the map does not move interleukin-17A enough under that claim. Secukinumab lowered interleukin-17A strongly, but the asthma context remains below phase 4 in the placed ChEMBL indication table without a replacing literature anchor, so the band stayed moderate. Vedolizumab claimed as a TNF antibody remained low, matching its integrin pharmacology [8].

### Synthetic schema coverage

One hundred and twenty synthetic protocols exercised schema coverage across listed, off-target and weak templates. More than one band was returned, confirming that the engine does not collapse all inputs to a single label. Synthetic rubric labels are an independent labelling function and are not used as engine targets.

## Discussion

PharmaCytoSim turns a familiar pharmacology problem into a software object: write the modulation claim before the score, then show how that claim sits on a versioned public map. The acceptance results show that the written band policy is recoverable on the placed snapshot, including for failure modes that matter in inflammatory drug development—wrong readout after receptor blockade, off-target antibody language, phase-limited contexts and indirect small-molecule couplings.

Several limits are intentional. The breadboard is linear occupancy, not a whole-body pharmacokinetic–pharmacodynamic model. Indication phase is taken as placed in ChEMBL; a marketed drug can still sit below phase 4 in that table for a given heading, and the band then stays moderate unless a verified paper anchors the context. Europe PMC anchors require title tokens; they are not a full-text evidence synthesis. Leave-one-out sensitivity audits map dependence; it is not a clinical hold-out across new patients. The design score asks whether the special-issue chain is complete; it does not certify that a modulation will work in a disease absent from the snapshot.

Relative to sibling manuscripts aimed at the same journal family, the scientific object here is pharmacological. CardioCytokineTx scores cardiovascular translational chains against curated outcome trials. FateMap screens stem-cell cytokine recipes with a gene-regulatory prior. PharmaCytoSim locks inflammatory pharmacology protocols against a ChEMBL-placed cytokine map. Dual submission of those objects as if they were one paper would be incorrect.

## Conclusion

We deliver a maturity level 5, fully reproducible PharmaCytoSim prototype: prospective locking of pharmacological cytokine-modulation protocols, an occupancy breadboard on a public ChEMBL-placed inflammatory network, and acceptance tests that recover pre-specified bands on landmark and novel cases with leave-one-out map sensitivity. The system supports protocol design and map auditing. It does not recommend doses, recruit patients, or replace a review board.

## Acknowledgement

During the preparation of this manuscript, the author utilized a large language model to draft prose from the implemented software and the cited literature. The author carefully reviewed and revised the output and accepts full responsibility for all content. ChEMBL data are from EMBL-EBI and are used under CC BY-SA 3.0.

## Funding Statement

The author received no specific funding for this study.

## Author Contributions

The author confirms contribution to the paper as follows: conceptualization, methodology, software, validation, formal analysis, investigation, data curation, writing—original draft preparation, writing—review and editing, visualization and project administration, Mohammad Parsa Sohrabi. The author reviewed the results and approved the final version of the manuscript.

## Availability of Data and Materials

The software, the frozen public snapshot, the acceptance cases and the script that regenerates `results.json` and the figures are openly available at https://github.com/parsasohrab1/6-Pharmacological-Modulation-of-Cytokine-Responses-in-Inflammatory-Diseases . No new biological measurements of human participants were generated for this study. ChEMBL is available from EMBL-EBI [9].

## Ethics Approval

Not applicable. The study did not involve human participants, human biospecimens or animals.

## Conflicts of Interest

The author is developing the PharmaCytoSim software described in this article, including a possible organisational licence and application programming interface. No other conflict of interest is declared.

## References

[1] Chung ES, Packer M, Lo KH, Fasanmade AA, Willerson JT. Randomized, double-blind, placebo-controlled, pilot trial of infliximab, a chimeric antibody to tumor necrosis factor-alpha, in patients with moderate-to-severe heart failure: results of the anti-TNF Therapy Against Congestive Heart Failure (ATTACH) trial. Circulation. 2003;107(25):3133-40. https://doi.org/10.1161/01.CIR.0000077913.60364.D2

[2] Mann DL, McMurray JJ, Packer M, Swedberg K, Borer JS, Colucci WS, et al. Targeted anticytokine therapy in patients with chronic heart failure: results of the Randomized Etanercept Worldwide Evaluation (RENEWAL). Circulation. 2004;109(13):1594-602. https://doi.org/10.1161/01.CIR.0000124490.27666.B2

[3] Lachmann HJ, Kone-Paut I, Kuemmerle-Deschner JB, Leslie KS, Hachulla E, Quartier P, et al. Use of canakinumab in the cryopyrin-associated periodic syndrome. N Engl J Med. 2009;360(23):2416-25. https://doi.org/10.1056/NEJMoa0810787

[4] Ridker PM, Everett BM, Thuren T, MacFadyen JG, Chang WH, Ballantyne C, et al. Antiinflammatory therapy with canakinumab for atherosclerotic disease. N Engl J Med. 2017;377(12):1119-31. https://doi.org/10.1056/NEJMoa1707914

[5] Smolen JS, Beaulieu A, Rubbert-Roth A, Ramos-Remus C, Rovensky J, Alecock E, et al. Effect of interleukin-6 receptor inhibition with tocilizumab in patients with rheumatoid arthritis (OPTION study): a double-blind, placebo-controlled, randomised trial. Lancet. 2008;371(9617):987-97. https://doi.org/10.1016/S0140-6736(08)60453-5

[6] van Vollenhoven RF, Fleischmann R, Cohen S, Lee EB, García Meijide JA, Wagner S, et al. Tofacitinib or adalimumab versus placebo in rheumatoid arthritis. N Engl J Med. 2012;367(6):508-19. https://doi.org/10.1056/NEJMoa1112072

[7] RECOVERY Collaborative Group, Horby P, Lim WS, Emberson JR, Mafham M, Bell JL, et al. Dexamethasone in hospitalized patients with Covid-19. N Engl J Med. 2021;384(8):693-704. https://doi.org/10.1056/NEJMoa2021436

[8] Feagan BG, Rutgeerts P, Sands BE, Hanauer S, Colombel JF, Sandborn WJ, et al. Vedolizumab as induction and maintenance therapy for ulcerative colitis. N Engl J Med. 2013;369(8):699-710. https://doi.org/10.1056/NEJMoa1215734

[9] Zdrazil B, Felix E, Hunter F, Manners EJ, Blackshaw J, Sydes S, et al. The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods. Nucleic Acids Res. 2024;52(D1):D1180-92. https://doi.org/10.1093/nar/gkad1004

[10] Sohrabi MP. PharmaCytoSim: pharmacological modulation of cytokine responses in inflammatory diseases [Internet]. GitHub; 2026. Available from: https://github.com/parsasohrab1/6-Pharmacological-Modulation-of-Cytokine-Responses-in-Inflammatory-Diseases

[11] Langley RG, Elewski BE, Lebwohl M, Reich K, Griffiths CEM, Papp K, et al. Secukinumab in plaque psoriasis—results of two phase 3 trials. N Engl J Med. 2014;371(4):326-38. https://doi.org/10.1056/NEJMoa1314258

[12] Castro M, Corren J, Pavord ID, Maspero J, Wenzel S, Rabe KF, et al. Dupilumab efficacy and safety in moderate-to-severe uncontrolled asthma. N Engl J Med. 2018;378(26):2486-96. https://doi.org/10.1056/NEJMoa1804092

[13] Leonardi CL, Kimball AB, Papp KA, Yeilding N, Guzzo C, Wang Y, et al. Efficacy and safety of ustekinumab, a human interleukin-12/23 monoclonal antibody, in patients with psoriasis: 76-week results from a randomised, double-blind, placebo-controlled trial (PHOENIX 1). Lancet. 2008;371(9625):1665-74. https://doi.org/10.1016/S0140-6736(08)60725-4

[14] Weinblatt ME, Keystone EC, Furst DE, Moreland LW, Weisman MH, Birbara CA, et al. Adalimumab, a fully human anti-tumor necrosis factor alpha monoclonal antibody, for the treatment of rheumatoid arthritis in patients taking concomitant methotrexate: the ARMADA trial. Arthritis Rheum. 2003;48(1):35-45. https://doi.org/10.1002/art.10697

[15] Furst DE, Schiff MH, Fleischmann RM, Strand V, Birbara CA, Compagnone D, et al. Adalimumab, a fully human anti tumor necrosis factor-alpha monoclonal antibody, and concomitant standard antirheumatic therapy for the treatment of rheumatoid arthritis: results of STAR (Safety Trial of Adalimumab in Rheumatoid Arthritis). J Rheumatol. 2003;30(12):2563-71.

[16] Morand EF, Furie R, Tanaka Y, Bruce IN, Askanase AD, Richez C, et al. Trial of anifrolumab in active systemic lupus erythematosus. N Engl J Med. 2020;382(3):211-21. https://doi.org/10.1056/NEJMoa1912196

[17] Locatelli F, Jordan MB, Allen C, Cesaro S, Rizzari C, Rao A, et al. Emapalumab in children with primary hemophagocytic lymphohistiocytosis. N Engl J Med. 2020;382(19):1811-22. https://doi.org/10.1056/NEJMoa1911326

[18] Verstovsek S, Mesa RA, Gotlib J, Levy RS, Gupta V, DiPersio JF, et al. A double-blind, placebo-controlled trial of ruxolitinib for myelofibrosis. N Engl J Med. 2012;366(9):799-807. https://doi.org/10.1056/NEJMoa1110557
