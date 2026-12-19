import csv
import re
import subprocess
import shutil
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import AllChem

ROOT = Path(r"C:\\Users\\DS\\Desktop\\딥러닝")
WORK = Path(r"C:\\Users\\DS\\deeplearning\\docking_main_bace")
LIG = WORK / "ligands"; OUT = WORK / "outputs"
LIG.mkdir(parents=True, exist_ok=True); OUT.mkdir(exist_ok=True)
for old in OUT.glob("*"):
    old.unlink()
shutil.copy2(Path(r"C:\\Users\\DS\\deeplearning\\week2_structure_validation\\4FM7_receptor.pdb"), WORK / "4FM7_receptor.pdb")
shutil.copy2(Path(r"C:\\Users\\DS\\deeplearning\\week2_structure_validation\\4FM7_0UP_native.sdf"), WORK / "4FM7_0UP_native.sdf")
sol = list(csv.DictReader((ROOT / "solubility.csv").open(encoding="utf-8-sig")))
rows = [r for r in sol if str(r["keep_logS_ge_neg4"]).lower() == "true"]
for row in rows:
    mol = Chem.AddHs(Chem.MolFromSmiles(row["smiles"]))
    if AllChem.EmbedMolecule(mol, randomSeed=13, useRandomCoords=True) == 0:
        AllChem.UFFOptimizeMolecule(mol, maxIters=100)
    w = Chem.SDWriter(str(LIG / f"{row['chembl_id']}.sdf")); w.write(mol); w.close()
assign = {r["chembl_id"]: (1 if i < (len(rows)+1)//2 else 2) for i, r in enumerate(rows)}

def run(row):
    cid = row["chembl_id"]; worker = assign[cid]
    out = f"worker{worker}_{cid}.sdf"; log = f"worker{worker}_{cid}.log"
    cmd = ["docker.exe", "--context", "desktop-linux", "run", "--rm", "--gpus", "all", "--entrypoint", "gnina", "-v", f"{WORK}:/work", "gnina/gnina:v1.3.3", "-r", "/work/4FM7_receptor.pdb", "-l", f"/work/ligands/{cid}.sdf", "--autobox_ligand", "/work/4FM7_0UP_native.sdf", "--autobox_add", "4", "--seed", "20261214", "--exhaustiveness", "8", "--num_modes", "3", "--cnn", "fast", "--cnn_scoring", "rescore", "-o", f"/work/outputs/{out}", "--log", f"/work/outputs/{log}"]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    text = p.stdout + "\n" + p.stderr
    line = next((x for x in text.splitlines() if re.match(r"^\s*1\s", x)), "")
    tok = line.split()
    affinity = float(tok[1]) if len(tok) >= 2 else ""
    cnn_pose = float(tok[3]) if len(tok) >= 4 else ""
    return {"chembl_id": cid, "worker": worker, "status": "success" if p.returncode == 0 and line else "failed", "returncode": p.returncode, "affinity_mode1_kcal_mol": affinity, "cnn_pose_score_mode1": cnn_pose, "output_sdf": out, "log": log}

with ThreadPoolExecutor(max_workers=2) as pool:
    results = [f.result() for f in as_completed([pool.submit(run, r) for r in rows])]
results.sort(key=lambda r: (r["worker"], r["chembl_id"]))
target = ROOT / "main_docking_outputs"; target.mkdir(exist_ok=True)
for p in OUT.glob("*"):
    shutil.copy2(p, target / p.name)
with (ROOT / "main_docking_results.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w=csv.DictWriter(f, fieldnames=results[0].keys()); w.writeheader(); w.writerows(results)
with (ROOT / "failures.csv").open("w", encoding="utf-8-sig", newline="") as f:
    failed=[r for r in results if r["status"] != "success"]; w=csv.DictWriter(f, fieldnames=results[0].keys()); w.writeheader(); w.writerows(failed)
print(f"input={len(rows)} success={sum(r['status']=='success' for r in results)} failed={sum(r['status']!='success' for r in results)} worker1={sum(r['worker']==1 for r in results)} worker2={sum(r['worker']==2 for r in results)}")
