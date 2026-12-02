# TRL 5 record — PharmaCytoSim

زیرسامانه یکپارچه در یک محیط داده‌ای مرتبط تمرین شده است: سازوکار و اندیکاسیون ChEMBL که در ۲ دسامبر ۲۰۲۶ گرفته شده، شناسه DrugBank و داروی KEGG از جعبه‌اطلاعات ویکی‌پدیا فقط وقتی ChEMBL صفحه با مولکول جاگذاری‌شده یکی باشد، CID پاب‌کم برای مولکول‌های کوچک به‌عنوان کلید STITCH، و عنوان‌های Europe PMC که قطعه مورد انتظار را در عنوان داشته باشند.

## Claim

A user can open the placed drug map, pre-register a modulation protocol, lock it, receive an explained band, and reproduce the lock. The content hash is computed from the protocol body and does not include the band or the score.

## What was held fixed before scoring

`backend/app/pharma/cases.py` states the expected band and the reason. `backend/app/pharma/simulate.py` does not read that file. Bands follow one policy:

- **High** when the claim matches a mapped class, at least two independent source tags are present, the context is phase 4 in the placed ChEMBL indications or has a verified literature anchor, the simulated readout moves at least 25% in the claimed direction, and the link is direct, class-direct (JAK or glucocorticoid), or a one-hop downstream edge of at least 25%. The claim class must be ligand neutralization, receptor blockade, JAK inhibition, or glucocorticoid agonism.
- **Moderate** when the direction agrees, the effect is at least 12%, and the case is indirect, off the phase-4 list, or not in those four classes.
- **Low** when the direction disagrees, the claim is off-target, or the effect stays under 12%.

Leave-one-out hides the named edge and rescores. A drop is a successful sensitivity result.

The solver is a linear occupancy breadboard. It is not a PBPK model and not a reanalysis of patient-level matrices. IL-6 receptor blockade reduces ligand clearance inside the breadboard; that term is why a claim that the IL-6 ligand falls is low, while a claim that it rises is high.

## Gates

| Gate | Threshold |
| --- | --- |
| Landmark and novel band accuracy | ≥ 0.65, with at least 8 cases each |
| Placed drugs / DrugBank accessions | ≥ 30 / ≥ 40 |
| Cytokine nodes / KEGG pathway ids | ≥ 12 / ≥ 6 |
| Leave-one-out drops | all listed cases drop |
| Synthetic protocols | ≥ 100, and more than one band |
| Verified PMIDs | ≥ 8 |
| Engine source contains `expected_band` | must not |

On the committed snapshot the gates pass. The booleans are in `data/validation/trl5_report.json`, written by:

```bash
python scripts/validate_trl5.py
```

## Not claimed

This is not a medical device, not a dose, and not evidence that a modulation will hold in a disease the snapshot does not list. Synthetic `rubric` values are an independent labeling function. ChEMBL indication phase is used as placed; a marketed drug can still sit below phase 4 in that table, and the band then stays moderate unless a verified paper anchors the context.
