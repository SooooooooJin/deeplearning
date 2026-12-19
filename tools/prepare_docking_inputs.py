from pathlib import Path
import csv
import shutil
from rdkit import Chem
from rdkit.Chem import AllChem

root = Path(r"C:\\Users\\DS\\Desktop\\딥러닝")
work = Path(r"C:\\Users\\DS\\deeplearning\\docking_work_bace")
work.mkdir(exist_ok=True)
outdir = root / "docking_inputs"
outdir.mkdir(exist_ok=True)
shutil.copy2(Path(r"C:\\Users\\DS\\deeplearning\\week2_structure_validation\\4FM7_receptor.pdb"), work / "4FM7_receptor.pdb")
shutil.copy2(Path(r"C:\\Users\\DS\\deeplearning\\week2_structure_validation\\4FM7_0UP_native.sdf"), work / "4FM7_0UP_native.sdf")

rows = []
with (root / "final_candidates.csv").open(encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        mol = Chem.AddHs(Chem.MolFromSmiles(row["smiles"]))
        if AllChem.EmbedMolecule(mol, randomSeed=13, useRandomCoords=True) == 0:
            AllChem.UFFOptimizeMolecule(mol, maxIters=200)
        cid = row["chembl_id"]
        path = work / f"{cid}.sdf"
        writer = Chem.SDWriter(str(path))
        mol.SetProp("CHEMBL_ID", cid); mol.SetProp("SMILES", row["smiles"]); writer.write(mol); writer.close()
        shutil.copy2(path, outdir / f"{cid}.sdf")
        rows.append({"chembl_id": cid, "ligand_sdf": str(outdir / f"{cid}.sdf"), "receptor": str(work / "4FM7_receptor.pdb"), "native_ligand": str(work / "4FM7_0UP_native.sdf"), "status": "prepared"})
with (root / "docking_manifest.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print(f"prepared={len(rows)}")
print(f"manifest={root/'docking_manifest.csv'}")
