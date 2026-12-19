import csv, re, shutil
from pathlib import Path

root = Path(r"C:\Users\DS\deeplearning")
work = root / "docking_main_bace"
out = work / "outputs"
rows = []
for log in sorted(out.glob("worker*_*.log")):
    m = re.match(r"worker([12])_(CHEMBL[^.]+)\.log$", log.name)
    if not m:
        continue
    worker, cid = int(m.group(1)), m.group(2)
    text = log.read_text(encoding="utf-8", errors="replace")
    hit = re.search(r"^\s*1\s+([-+]?\d+(?:\.\d+)?)\s+[-+]?\d+(?:\.\d+)?\s+([-+]?\d+(?:\.\d+)?)\s+[-+]?\d+(?:\.\d+)?\s*$", text, re.M)
    sdf = out / f"worker{worker}_{cid}.sdf"
    rows.append({
        "chembl_id": cid,
        "worker": worker,
        "status": "success" if hit and sdf.exists() and sdf.stat().st_size > 0 else "failed",
        "returncode": 0 if hit and sdf.exists() and sdf.stat().st_size > 0 else 1,
        "affinity_mode1_kcal_mol": hit.group(1) if hit else "",
        "cnn_pose_score_mode1": hit.group(2) if hit else "",
        "output_sdf": sdf.name,
        "log": log.name,
    })
rows.sort(key=lambda x: (x["worker"], x["chembl_id"]))
target = root / "main_docking_outputs"
target.mkdir(exist_ok=True)
for p in out.iterdir():
    shutil.copy2(p, target / p.name)
for dest in [root, Path(r"C:\Users\DS\Desktop\딥러닝")]:
    with (dest / "main_docking_results.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    with (dest / "failures.csv").open("w", encoding="utf-8-sig", newline="") as f:
        failed = [r for r in rows if r["status"] != "success"]
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(failed)
print(f"input={len(rows)} success={sum(r['status']=='success' for r in rows)} failed={sum(r['status']!='success' for r in rows)}")
