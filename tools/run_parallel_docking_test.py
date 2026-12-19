import csv
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(r"C:\\Users\\DS\\Desktop\\딥러닝")
WORK = Path(r"C:\\Users\\DS\\deeplearning\\docking_work_bace")
OUT = WORK / "parallel_outputs"
OUT.mkdir(exist_ok=True)
rows = list(csv.DictReader((ROOT / "final_candidates.csv").open(encoding="utf-8-sig")))[:12]
assignments = {row["chembl_id"]: (1 if i < 6 else 2) for i, row in enumerate(rows)}

def run_one(row):
    cid = row["chembl_id"]
    out_name = f"worker{assignments[cid]}_{cid}.sdf"
    log_name = f"worker{assignments[cid]}_{cid}.log"
    cmd = ["docker.exe", "--context", "desktop-linux", "run", "--rm", "--entrypoint", "gnina", "-v", f"{WORK}:/work", "gnina/gnina:v1.3.3", "-r", "/work/4FM7_receptor.pdb", "-l", f"/work/{cid}.sdf", "--autobox_ligand", "/work/4FM7_0UP_native.sdf", "--autobox_add", "4", "--seed", "20261214", "--exhaustiveness", "8", "--num_modes", "3", "--cnn_scoring", "none", "--no_gpu", "-o", f"/work/parallel_outputs/{out_name}", "--log", f"/work/parallel_outputs/{log_name}"]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    text = proc.stdout + "\n" + proc.stderr
    match = re.search(r"^\s*1\s+(-?\d+\.\d+)", text, re.MULTILINE)
    return {"chembl_id": cid, "worker": assignments[cid], "status": "success" if proc.returncode == 0 and match else "failed", "returncode": proc.returncode, "affinity_mode1_kcal_mol": float(match.group(1)) if match else "", "output_sdf": out_name, "log": log_name}

with ThreadPoolExecutor(max_workers=2) as pool:
    futures = [pool.submit(run_one, row) for row in rows]
    results = [f.result() for f in as_completed(futures)]
results.sort(key=lambda r: (r["worker"], r["chembl_id"]))
target = ROOT / "parallel_docking_outputs"; target.mkdir(exist_ok=True)
for p in OUT.glob("*"):
    shutil.copy2(p, target / p.name)
with (ROOT / "parallel_docking_results.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=results[0].keys()); w.writeheader(); w.writerows(results)
failed = [r for r in results if r["status"] != "success"]
with (ROOT / "parallel_failures.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=results[0].keys()); w.writeheader(); w.writerows(failed)
ids = [r["chembl_id"] for r in results]
audit = {"input_n": len(rows), "success_n": sum(r["status"] == "success" for r in results), "failure_n": len(failed), "input_equals_success_plus_failure": len(rows) == len(results), "duplicate_id_n": len(ids) - len(set(ids)), "worker_1_n": sum(r["worker"] == 1 for r in results), "worker_2_n": sum(r["worker"] == 2 for r in results), "same_seed": 20261214}
(ROOT / "parallel_docking_audit.json").write_text(__import__("json").dumps(audit, indent=2), encoding="utf-8")
print(audit)
