# Project file manifest

This repository preserves the computational work completed in weeks 1-4.

| Area | Main evidence |
|---|---|
| Week 1 | `experiment/target/target_evidence.md`, `docs/HANDOFF_2026-11-25.md` |
| Week 2 | `experiment/structure_validation/` with PDB, CIF, SDF and logs |
| Week 3 | `experiment/screening/` with SMILES, solubility and ADMET outputs |
| Week 4 | `experiment/docking/main_docking_results.csv`, `experiment/docking/failures.csv`, docking SDF/log directories |
| Rules | `skill/screening-report/SKILL.md` |
| Scripts | `tools/` |
| Deliverables | `report/` |

The fixed sample contains 512 valid unique molecules: 453 pass Ro5 (at most one violation), and 59 are excluded (more than one violation). There are 442 scaffold groups. The teaching example keeps one representative per group (442 molecules), with 121 passing predicted logS >= -4. The project keeps up to three per group (450 molecules), with 159 passing its separately fitted solubility model and 159 successful main docking rows. Keep these runs separate.

The complete weekly record, model definitions, source locations, known discrepancies, and report regeneration rules are in `skill/screening-report/SKILL.md` and its `references/project-record.md`. Small original count, metric, activity and final REINVENT tables are preserved under `skill/screening-report/references/evidence/`. Run `python skill/screening-report/scripts/verify_evidence.py` to check local evidence consistency.
