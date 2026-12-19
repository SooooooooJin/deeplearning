# Week 2 — structure selection and native-ligand redocking

Date: 2026-11-27  
GNINA: `gnina/gnina:v1.3.3`  
Redocking seed: `20261127`  
Search settings: exhaustiveness 8, 9 output modes, native-ligand autobox, CNN scoring disabled.

## Structure selection

| Target | Selected structure | Organism / sequence | Mutations | Resolution | Co-crystal ligand | Decision |
|---|---|---|---|---:|---|---|
| BACE1 | [4FM7](https://www.rcsb.org/structure/4FM7) | Human (*Homo sapiens*) | None reported | 1.56 Å | 0UP, an organic inhibitor (Compound 14g) | Meets the selection criteria; use for BACE1. |
| EGFR | [1M17](https://www.rcsb.org/structure/1M17) | Human (*Homo sapiens*) | Wild type | 2.60 Å | AQ4, erlotinib | Meets the criteria and is the structure specified in W13 p.7. |

The BACE1 structures previously considered (4FCO, 3UQU, 3TPP and 2NTR) report mutations in their RCSB entries, so 4FM7 is the better fit for the requested wild-type comparison. The EGFR ligand AQ4 is erlotinib, not a buffer or salt.

## Redocking method

For each entry, the chain-A protein ATOM records were saved as a receptor, excluding the co-crystallized ligand, waters and other HETATM records. The corresponding native inhibitor was saved separately. Ligand bond orders came from the RCSB Chemical Component Dictionary; deposited ligand coordinates were transferred by matching the ideal CCD coordinates. GNINA redocked each ligand into a box derived from that ligand, with the same seed and search settings for both targets. No coordinates were manually placed.

Heavy-atom RMSD was calculated against the crystallographic ligand after symmetry-equivalent atom matching. GNINA writes an extra hydrogen and can reorder atoms in the output SDF, so the output atom order was mapped back to the native ligand using the `--score_only` pose, whose heavy-atom coordinates match the crystal ligand exactly. RMSDs below are for the nine generated poses; GNINA’s affinity rank and RMSD rank are not necessarily the same.

## Results

| Target | Best affinity-ranked pose (mode 1) | Lowest-RMSD pose | Result |
|---|---:|---:|---|
| BACE1 / 4FM7 / 0UP | −9.74 kcal/mol; RMSD 0.22 Å | Mode 1; 0.22 Å | Recovered native pose. |
| EGFR / 1M17 / AQ4 | −7.16 kcal/mol; RMSD 8.35 Å | Mode 3; 1.24 Å (affinity −6.93 kcal/mol) | Native-like pose occurs in the output ensemble, but is not GNINA’s top affinity-ranked pose. |

Using the common heavy-atom RMSD ≤2 Å pose-recovery criterion, both structures have a recovered native-like pose among the nine generated modes. For EGFR, do not claim that the top-ranked pose passed: its RMSD is 8.35 Å. If downstream work accepts only GNINA’s first-ranked pose, EGFR needs a follow-up run or another structure/search setup.

## Reproducibility files

- `4FM7.pdb`, `1M17.pdb`: downloaded PDB coordinate entries.
- `4FM7_receptor.pdb`, `1M17_receptor.pdb`: chain-A, ligand-free receptors used for docking.
- `4FM7_0UP_native.sdf`, `1M17_AQ4_native.sdf`: CCD bond-order ligands at deposited coordinates.
- `4FM7_redock_seed20261127.sdf`, `1M17_redock_seed20261127.sdf`: GNINA pose ensembles.
- `*_redock_seed20261127.log`: GNINA run logs.
- `*_native_score.sdf` / `*_native_score.log`: score-only coordinate and input checks.

### Run limitations

Docker reports no GPU available inside the container. CNN scoring was therefore disabled; the reported ranking/affinity is GNINA’s empirical Vina-style scoring, not a CNN score. Receptors were prepared as ATOM-only chain A files, so crystallographic waters, ions, alternate chains and other hetero components were excluded. This is a focused course-project redocking check, not a full validation of protonation states or receptor preparation.
