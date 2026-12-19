import csv, re, shutil, subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from rdkit import Chem
from rdkit.Chem import AllChem

ROOT=Path(r"C:\Users\DS\Desktop\딥러닝")
WORK=Path(r"C:\Users\DS\deeplearning\reinvent_docking")
LIG=WORK/"ligands"; OUT=WORK/"outputs"; LIG.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
for p in OUT.glob("*"): p.unlink()
shutil.copy2(Path(r"C:\Users\DS\deeplearning\week2_structure_validation\4FM7_receptor.pdb"),WORK/"4FM7_receptor.pdb")
shutil.copy2(Path(r"C:\Users\DS\deeplearning\week2_structure_validation\4FM7_0UP_native.sdf"),WORK/"4FM7_0UP_native.sdf")
rows=list(csv.DictReader((ROOT/"reinvent_docking_candidates.csv").open(encoding="utf-8-sig")))
for r in rows:
    m=Chem.AddHs(Chem.MolFromSmiles(r["smiles"])); AllChem.EmbedMolecule(m,randomSeed=13,useRandomCoords=True); AllChem.UFFOptimizeMolecule(m,maxIters=100)
    w=Chem.SDWriter(str(LIG/(r["generated_index"]+".sdf"))); w.write(m); w.close()
def run(r):
    name=r["generated_index"]; out=f"{name}.sdf"; log=f"{name}.log"
    cmd=["docker.exe","--context","desktop-linux","run","--rm","--gpus","all","--entrypoint","gnina","-v",f"{WORK}:/work","gnina/gnina:v1.3.3","-r","/work/4FM7_receptor.pdb","-l",f"/work/ligands/{name}.sdf","--autobox_ligand","/work/4FM7_0UP_native.sdf","--autobox_add","4","--seed","20261214","--exhaustiveness","8","--num_modes","3","--cnn","fast","--cnn_scoring","rescore","-o",f"/work/outputs/{out}","--log",f"/work/outputs/{log}"]
    p=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",errors="replace"); text=p.stdout+"\n"+p.stderr; hit=next((x for x in text.splitlines() if re.match(r"^\s*1\s",x)),""); tok=hit.split()
    r=dict(r); r.update(status="success" if p.returncode==0 and hit else "failed",returncode=p.returncode,affinity_mode1_kcal_mol=tok[1] if len(tok)>1 else "",cnn_pose_score_mode1=tok[3] if len(tok)>3 else "",output_sdf=out,log=log); return r
with ThreadPoolExecutor(max_workers=2) as pool: result=[f.result() for f in as_completed([pool.submit(run,r) for r in rows])]
result.sort(key=lambda r:int(r["reinvent_rank"])); target=ROOT/"reinvent_docking_outputs"; target.mkdir(exist_ok=True)
for p in OUT.iterdir(): shutil.copy2(p,target/p.name)
with (ROOT/"reinvent_docking_results.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=result[0].keys());w.writeheader();w.writerows(result)
with (ROOT/"reinvent_docking_failures.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=result[0].keys());w.writeheader();w.writerows([r for r in result if r["status"]!="success"])
print(f"input={len(result)} success={sum(r['status']=='success' for r in result)} failed={sum(r['status']!='success' for r in result)}")
