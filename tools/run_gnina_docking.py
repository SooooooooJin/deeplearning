import csv
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(r"C:\\Users\\DS\\Desktop\\딥러닝")
WORK = Path(r"C:\\Users\\DS\\deeplearning\\docking_work_bace")
OUTDIR = WORK / "outputs"
OUTDIR.mkdir(exist_ok=True)
rows = list(csv.DictReader((ROOT / "final_candidates.csv").open(encoding="utf-8-sig")))
results = []
for i, row in enumerate(rows, start=1):
    cid = row["chembl_id"]
    out_name = f"{cid}_docked.sdf"
    log_name = f"{cid}_docking.log"
    cmd = ["docker.exe", "--context", "desktop-linux", "run", "--rm", "--entrypoint", "gnina", "-v", f"{WORK}: /work".replace(": ", ":"), "gnina/gnina:v1.3.3", "-r", "/work/4FM7_receptor.pdb", "-l", f"/work/{cid}.sdf", "--autobox_ligand", "/work/4FM7_0UP_native.sdf", "--autobox_add", "4", "--seed", "20261214", "--exhaustiveness", "8", "--num_modes", "3", "--cnn_scoring", "none", "--no_gpu", "-o", f"/work/outputs/{out_name}", "--log", f"/work/outputs/{log_name}"]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    combined = proc.stdout + "\n" + proc.stderr
    mode1 = re.search(r"^\s*1\s+(-?\d+\.\d+)", combined, re.MULTILINE)
    results.append({"chembl_id": cid, "status": "success" if proc.returncode == 0 and mode1 else "failed", "returncode": proc.returncode, "affinity_mode1_kcal_mol": float(mode1.group(1)) if mode1 else "", "output_sdf": str(ROOT / "docking_outputs" / out_name), "log": str(ROOT / "docking_outputs" / log_name)})
    print(f"[{i}/{len(rows)}] {cid} status={results[-1]['status']} affinity={results[-1]['affinity_mode1_kcal_mol']}", flush=True)

target_out = ROOT / "docking_outputs"
target_out.mkdir(exist_ok=True)
for p in OUTDIR.glob("*"):
    shutil.copy2(p, target_out / p.name)
with (ROOT / "docking_results.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=results[0].keys()); w.writeheader(); w.writerows(results)
with (ROOT / "failures.csv").open("w", encoding="utf-8-sig", newline="") as f:
    failed = [r for r in results if r["status"] != "success"]
    w = csv.DictWriter(f, fieldnames=results[0].keys()); w.writeheader(); w.writerows(failed)
print(f"complete success={sum(r['status']=='success' for r in results)} failed={sum(r['status']!='success' for r in results)}")
