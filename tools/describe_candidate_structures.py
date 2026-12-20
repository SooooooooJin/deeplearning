#!/usr/bin/env python
"""최종 검토 후보 10개와 생성 후보 8개의 구조 특징을 SMILES 에서 세어 둔다.

3.6 과 3.7 의 "구조가 무엇을 공유하고 어디서 갈리는지" 는 평가 항목이다. 그림만 보고
적으면 근거가 남지 않으므로, RDKit 으로 센 값을 여기서 뽑아 SKILL.md 에 적는다.

사용: python tools/describe_candidate_structures.py
"""
import csv
import json
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "experiment" / "final_selection" / "final_main_candidates.csv"
REINVENT = ROOT / "final_reinvent_candidates.sdf"

# (이름, SMARTS). 고리는 고리 크기와 원자 종류로 구분한다.
GROUPS = [
    ("piperidine", "[NX3;R]1[CX4;R][CX4;R][CX4;R][CX4;R][CX4;R]1"),
    ("pyrrolidine", "[NX3;R]1[CX4;R][CX4;R][CX4;R][CX4;R]1"),
    ("piperazine", "[NX3;R]1[CX4;R][CX4;R][NX3;R][CX4;R][CX4;R]1"),
    ("amide", "[CX3](=O)[NX3]"),
    ("ester", "[CX3](=O)[OX2][#6]"),
    ("ether", "[OD2]([#6])[#6]"),
    ("carbonyl", "[CX3]=O"),
    ("hydroxyl", "[OX2H]"),
    ("sulfonyl", "[SX4](=O)(=O)"),
    ("halogen", "[F,Cl,Br,I]"),
    ("aromatic_N_hetero", "[n]"),
]


def describe(name, smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return {"id": name, "error": "parse 실패"}
    ri = mol.GetRingInfo()
    hits = [g for g, sma in GROUPS
            if mol.HasSubstructMatch(Chem.MolFromSmarts(sma))]
    return {
        "id": name,
        "ring_count": ri.NumRings(),
        "aromatic_rings": rdMolDescriptors.CalcNumAromaticRings(mol),
        "aliphatic_rings": rdMolDescriptors.CalcNumAliphaticRings(mol),
        "ring_N": sum(1 for a in mol.GetAtoms()
                      if a.GetSymbol() == "N" and a.IsInRing()),
        "total_N": sum(1 for a in mol.GetAtoms() if a.GetSymbol() == "N"),
        "heavy_atoms": mol.GetNumHeavyAtoms(),
        "mw": round(Descriptors.MolWt(mol), 1),
        "groups": hits,
    }


def main():
    rows = []
    with FINAL.open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            rows.append(describe(r["chembl_id"], r["smiles"]))

    gen = []
    # 경로에 한글이 있으면 RDKit 의 C++ 파일 입출력이 "Bad input file" 로 막힌다.
    # 바이트로 읽어 메모리에서 넘긴다.
    with REINVENT.open("rb") as fh:
        supplier = Chem.ForwardSDMolSupplier(fh)
        gen_mols = [m for m in supplier]
    for mol in gen_mols:
        if mol is None:
            continue
        name = mol.GetProp("_Name") if mol.HasProp("_Name") else "?"
        gen.append(describe(name, Chem.MolToSmiles(mol)))

    for title, group in (("최종 검토 후보 10개", rows), ("생성 최종 후보 8개", gen)):
        print("=== %s (%d개) ===" % (title, len(group)))
        for d in group:
            if "error" in d:
                print("  %-14s %s" % (d["id"], d["error"]))
                continue
            print("  %-14s 고리 %d(방향 %d/지방 %d) 고리N %d 중원자 %2d MW %6.1f  %s"
                  % (d["id"], d["ring_count"], d["aromatic_rings"], d["aliphatic_rings"],
                     d["ring_N"], d["heavy_atoms"], d["mw"], ", ".join(d["groups"])))
        acyclic = [d["id"] for d in group if d.get("ring_count") == 0]
        with_ringN = [d["id"] for d in group if d.get("ring_N", 0) > 0]
        print("  -- 고리 없음: %s" % (", ".join(acyclic) if acyclic else "없음"))
        print("  -- 고리 질소 있음: %d개" % len(with_ringN))
        for g, _ in GROUPS:
            n = sum(1 for d in group if g in d.get("groups", []))
            if n:
                print("  -- %-18s %d개" % (g, n))
        sizes = [d["heavy_atoms"] for d in group if "heavy_atoms" in d]
        print("  -- 중원자 수 %d ~ %d" % (min(sizes), max(sizes)))
        print()

    out = ROOT / "experiment" / "final_selection" / "structure_features.json"
    out.write_text(json.dumps({"final_10": rows, "reinvent_8": gen},
                              ensure_ascii=False, indent=2), encoding="utf-8")
    print("저장:", out)


if __name__ == "__main__":
    main()
