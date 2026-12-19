---
name: screening-report
description: Create auditable computational screening reports from verified local artifacts.
---

# Screening Report Skill

Write Korean reports that keep targets, inputs, criteria, calculated results, exceptions and interpretations traceable. Never infer missing values. State that results are an initial computational screening priority.

## Evidence contract

### Week 1: target evidence

- Read `target_evidence.md` before writing target claims.
- Candidate targets: BACE1 and EGFR. EGFR context is EGFR altered NSCLC.
- EGFR structure reference: PDB `1M17`, wild type EGFR kinase domain with erlotinib.
- BACE1 calculations are exploratory screening only.

### Week 2: structure preparation

- Read `week2_structure_validation/` for receptor, native ligand, CIF/PDB/SDF and logs.
- Preserve receptor identity, ligand identity, seed, docking box and log path.
- A docking score is not a redocking success. If RMSD/overlap is unavailable, report pose validation as pending.

### Week 3: screening and prediction

- Keep Ro5, scaffold, activity, solubility and ADMET as independent evidence streams.
- Verify the current project counts from local files: 512 input candidates, 453 Ro5 violations, 59 Ro5 passes, 442 scaffold analysis candidates, and 121 candidates with predicted logS >= -4.
- Report the ESOL MLP MAE as approximately 0.70 and mark boundary candidates uncertain.

### Week 4: docking and generated candidates

- `main_docking_results.csv` is the authoritative docking index.
- Keep `affinity_mode1_kcal_mol` and `cnn_pose_score_mode1` as separate metrics. Never add them or convert one into the other.
- Retain `docking_main_bace/`, `docking_work_bace/`, `reinvent_docking/`, `failures.csv`, worker logs and output SDF files.
- A failed job is not a negative biological result.

## Required report sections

1. Scope and abstract.
2. Target, disease and structure evidence.
3. Week 1 to week 4 methods and artifacts.
4. Candidate input, Ro5 and scaffold results.
5. Activity, solubility and ADMET results with metric definitions.
6. Docking setup, success/failure accounting, complete molecule table, affinity table and CNN pose table.
7. REINVENT candidate results and limitations.
8. Reproducibility, provenance, stopping conditions and next steps.
9. Full docking index and evidence file appendix.

## Stopping rules

- Stop if required files are missing, counts disagree, IDs are unexpectedly duplicated, score columns are ambiguous, or model output is presented as an experiment.
- Check every count against a source file and denominator.
- Keep success and failure states separate and show return codes.
- Do not store API keys, tokens or private credentials.

## Repository layout

```text
experiment/                  # week 1-4 inputs and outputs
skill/screening-report/      # this skill
report/                      # Word/PDF deliverables
tools/                       # scripts and checks
docs/                        # handoff and target evidence
```
