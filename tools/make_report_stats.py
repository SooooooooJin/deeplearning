"""보고서가 인용할 수치를 결과 파일에서 계산해 experiment/report_stats.json 에 쓰고, 그림을 그린다.

실행: <python> tools/make_report_stats.py
근거 파일만 읽고, 원본 결과 파일은 고치지 않는다.
"""
import csv
import json
import re
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "report" / "figures"
FIG.mkdir(parents=True, exist_ok=True)


def read_csv(rel):
    with open(ROOT / rel, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def pearson(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sx = (sum((x - mx) ** 2 for x in xs)) ** 0.5
    sy = (sum((y - my) ** 2 for y in ys)) ** 0.5
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sx * sy)


dock = read_csv("experiment/docking/main_docking_results.csv")
fail = read_csv("experiment/docking/failures.csv")
sol = read_csv("experiment/screening/activity_input_experiment_solubility.csv")
admet = read_csv("experiment/screening/admet_predictions.csv")

aff = [float(r["affinity_mode1_kcal_mol"]) for r in dock]
cnn = [float(r["cnn_pose_score_mode1"]) for r in dock]
logs = [float(r["pred_logS"]) for r in sol]
dock_ids = {r["chembl_id"] for r in dock}
sol_ids = {r["id"] for r in sol}
keep_ids = {r["id"] for r in sol if r["keep_logS_ge_neg4"] == "1"}

# REINVENT 최종 후보는 SDF 의 속성 필드에서 읽는다.
sdf = (ROOT / "final_reinvent_candidates.sdf").read_text(encoding="utf-8")
reinvent = []
for rec in sdf.split("$$$$"):
    if "<candidate_id>" not in rec:
        continue
    d = dict(re.findall(r">\s+<(\w+)>[^\n]*\n([^\n]*)", rec))
    reinvent.append({
        "candidate_id": d["candidate_id"].strip(),
        "final_rank": int(d["final_rank"]),
        "affinity_kcal_mol": float(d["docking_affinity_kcal_mol"]),
        "cnn_pose_score": float(d["cnn_pose_score"]),
    })
reinvent.sort(key=lambda r: r["final_rank"])

rein_dock = []
for p in sorted((ROOT / "reinvent_docking" / "outputs").glob("*.sdf"), key=lambda p: int(p.stem)):
    t = p.read_text(encoding="utf-8").split("$$$$")[0]
    rein_dock.append({
        "generated_index": int(p.stem),
        "affinity_kcal_mol": round(float(re.search(r"<minimizedAffinity>\n([^\n]+)", t).group(1)), 2),
        "cnn_pose_score": round(float(re.search(r"<CNNscore>\n([^\n]+)", t).group(1)), 4),
    })

stats = {
    "docking_main": {
        "rows": len(dock),
        "unique_ids": len(dock_ids),
        "status_success": sum(1 for r in dock if r["status"] == "success"),
        "returncode_zero": sum(1 for r in dock if r["returncode"] == "0"),
        "failure_rows": len(fail),
        "worker1": sum(1 for r in dock if r["worker"] == "1"),
        "worker2": sum(1 for r in dock if r["worker"] == "2"),
        "affinity_min": min(aff),
        "affinity_max": max(aff),
        "affinity_mean": round(sum(aff) / len(aff), 2),
        "affinity_median": round(statistics.median(aff), 2),
        "affinity_sd": round(statistics.pstdev(aff), 2),
        "affinity_le_minus8": sum(1 for v in aff if v <= -8.0),
        "affinity_le_minus7": sum(1 for v in aff if v <= -7.0),
        "cnn_min": min(cnn),
        "cnn_max": max(cnn),
        "cnn_mean": round(sum(cnn) / len(cnn), 4),
        "cnn_median": round(statistics.median(cnn), 4),
        "cnn_ge_0p8": sum(1 for v in cnn if v >= 0.8),
        "pearson_affinity_cnn": round(pearson(aff, cnn), 3),
        "top_affinity": [
            {"chembl_id": r["chembl_id"], "affinity_kcal_mol": float(r["affinity_mode1_kcal_mol"]),
             "cnn_pose_score": float(r["cnn_pose_score_mode1"])}
            for r in sorted(dock, key=lambda r: float(r["affinity_mode1_kcal_mol"]))[:10]
        ],
        "top_cnn": [
            {"chembl_id": r["chembl_id"], "cnn_pose_score": float(r["cnn_pose_score_mode1"]),
             "affinity_kcal_mol": float(r["affinity_mode1_kcal_mol"])}
            for r in sorted(dock, key=lambda r: -float(r["cnn_pose_score_mode1"]))[:10]
        ],
    },
    "screening": {
        "solubility_rows": len(sol),
        "solubility_unique_ids": len(sol_ids),
        "logS_pass_ge_minus4": len(keep_ids),
        "logS_min": round(min(logs), 3),
        "logS_max": round(max(logs), 3),
        "logS_mean": round(sum(logs) / len(logs), 3),
        "admet_rows_in_repo": len(admet),
        "admet_smiles_in_repo": [r["smiles"] for r in admet],
    },
    "set_overlap": {
        "docking_ids_in_solubility_file": len(dock_ids & sol_ids),
        "docking_ids_not_in_solubility_file": sorted(dock_ids - sol_ids),
        "docking_ids_in_logS_pass_set": len(dock_ids & keep_ids),
        "docking_ids_outside_logS_pass_set": len(dock_ids - keep_ids),
    },
    "reinvent": {
        "sampled": 100,
        "docked": len(rein_dock),
        "final_candidates": len(reinvent),
        "docked_detail": rein_dock,
        "final_detail": reinvent,
        "final_affinity_best": min(r["affinity_kcal_mol"] for r in reinvent),
        "final_affinity_worst": max(r["affinity_kcal_mol"] for r in reinvent),
        "final_cnn_best": max(r["cnn_pose_score"] for r in reinvent),
        "final_cnn_worst": min(r["cnn_pose_score"] for r in reinvent),
    },
    "ro5_criterion": {
        "molecular_weight_max": 500,
        "logp_max": 5,
        "hbd_max": 5,
        "hba_max": 10,
        "violations_allowed": 1,
    },
    "environment": {
        "chembl_release": 37,
        "gnina": "v1.3.3 master:6fe1ce2",
        "docker_desktop": "4.90.0",
        "docker_engine": "29.7.2",
        "gpu": "RTX 4060",
        "gpu_driver": "610.88",
        "gpu_in_container": False,
        "rdkit": "2026.09.2",
        "torch": "2.15.0+cpu",
        "pandas": "3.1.1",
        "chemprop": "2.3.1",
        "transformers": "5.22.1",
        "deepchem": "not installed",
        "opencode": "1.19.5",
        "esol_mlp_validation_mae": 0.70,
        "redock_seed": 20261127,
        "redock_exhaustiveness": 8,
        "redock_modes": 9,
    },
    "funnel": {
        "chembl_rows": 2897819,
        "hash_sample": 512,
        "ro5_pass_violations_le_1": 453,
        "ro5_fail": 59,
        "scaffold_representatives": 442,
        "logS_pass": 121,
        "docked": len(dock),
        "reinvent_final": len(reinvent),
    },
}

(ROOT / "experiment" / "report_stats.json").write_text(
    json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": "Malgun Gothic", "axes.unicode_minus": False,
                     "font.size": 10, "figure.dpi": 150})

# 그림 1: 후보 수 변화
fig, ax = plt.subplots(figsize=(8, 4.2), constrained_layout=True)
labels = ["ChEMBL 전체", "고정 해시 표본", "Ro5 통과", "골격 대표", "용해도 통과", "도킹 완료"]
vals = [2897819, 512, 453, 442, 121, len(dock)]
bars = ax.bar(labels, vals, color="#4C72B0", edgecolor="#333")
ax.set_yscale("log")
ax.bar_label(bars, fmt="%d", padding=2)
ax.set_ylabel("분자 수 (로그 눈금)")
ax.set_title("단계별 후보 수")
ax.grid(axis="y", alpha=.25)
fig.savefig(FIG / "fig1_funnel.png", bbox_inches="tight", facecolor="white")
plt.close(fig)

# 그림 2: affinity 분포
fig, ax = plt.subplots(figsize=(7, 4.2), constrained_layout=True)
ax.hist(aff, bins=20, color="#55A868", edgecolor="#333")
ax.axvline(stats["docking_main"]["affinity_median"], color="#C44E52", ls="--",
           label="중앙값 %.2f kcal/mol" % stats["docking_main"]["affinity_median"])
ax.set_xlabel("GNINA mode 1 affinity (kcal/mol, 낮을수록 유리)")
ax.set_ylabel("분자 수")
ax.set_title("도킹 affinity 분포 (%d개)" % len(aff))
ax.legend()
ax.grid(axis="y", alpha=.25)
fig.savefig(FIG / "fig2_affinity_hist.png", bbox_inches="tight", facecolor="white")
plt.close(fig)

# 그림 3: affinity 와 CNN pose score
fig, ax = plt.subplots(figsize=(6.4, 5), constrained_layout=True)
ax.scatter(aff, cnn, s=26, c="#4C72B0", alpha=.7, edgecolor="none")
ax.set_xlabel("affinity (kcal/mol)")
ax.set_ylabel("CNN pose score")
ax.set_title("두 점수의 관계 (r = %.3f)" % stats["docking_main"]["pearson_affinity_cnn"])
ax.grid(alpha=.25)
fig.savefig(FIG / "fig3_affinity_vs_cnn.png", bbox_inches="tight", facecolor="white")
plt.close(fig)

# 그림 4: 용해도 예측 분포
fig, ax = plt.subplots(figsize=(7, 4.2), constrained_layout=True)
ax.hist(logs, bins=25, color="#8172B2", edgecolor="#333")
ax.axvline(-4, color="#C44E52", ls="--", label="기준 logS = -4 (통과 %d개)" % len(keep_ids))
ax.set_xlabel("예측 logS")
ax.set_ylabel("분자 수")
ax.set_title("ESOL MLP 용해도 예측 분포 (%d개)" % len(logs))
ax.legend()
ax.grid(axis="y", alpha=.25)
fig.savefig(FIG / "fig4_logs_hist.png", bbox_inches="tight", facecolor="white")
plt.close(fig)

# 그림 5: REINVENT 최종 후보
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), constrained_layout=True)
ids = [r["candidate_id"] for r in reinvent]
axes[0].bar(ids, [r["affinity_kcal_mol"] for r in reinvent], color="#4C72B0", edgecolor="#333")
axes[0].set_ylabel("affinity (kcal/mol)")
axes[0].set_title("REINVENT 최종 후보 affinity")
axes[1].bar(ids, [r["cnn_pose_score"] for r in reinvent], color="#55A868", edgecolor="#333")
axes[1].set_ylabel("CNN pose score")
axes[1].set_title("REINVENT 최종 후보 pose score")
for a in axes:
    a.tick_params(axis="x", rotation=60)
    a.grid(axis="y", alpha=.25)
fig.savefig(FIG / "fig5_reinvent.png", bbox_inches="tight", facecolor="white")
plt.close(fig)

print("report_stats.json 과 그림 5개를 만들었다:", FIG)
