"""보고서 부록의 도킹 전체 목록을 결과 CSV 에서 만들어 넣는다.

report/report.md 의 `<!-- appendix-docking-table -->` 줄을 159행 표로 바꾼다.
모델이 159행을 손으로 옮겨 적으면 값이 달라지므로, 이 표는 항상 스크립트가 만든다.

실행: <python> tools/insert_appendix_table.py
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "report" / "report.md"
MARK = "<!-- appendix-docking-table -->"

with open(ROOT / "experiment/docking/main_docking_results.csv", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
rows.sort(key=lambda r: float(r["affinity_mode1_kcal_mol"]))

table = ["| ChEMBL ID | worker | status | returncode | affinity (kcal/mol) | CNN pose score |",
         "|---|---:|---|---:|---:|---:|"]
for r in rows:
    table.append("| %s | %s | %s | %s | %s | %s |" % (
        r["chembl_id"], r["worker"], r["status"], r["returncode"],
        r["affinity_mode1_kcal_mol"], r["cnn_pose_score_mode1"]))

text = REPORT.read_text(encoding="utf-8")
if MARK not in text:
    print("표 자리 표시(%s)가 report.md 에 없다." % MARK)
    sys.exit(1)
REPORT.write_text(text.replace(MARK, "\n".join(table)), encoding="utf-8")
print("부록 표 %d행을 넣었다(affinity 오름차순)." % len(rows))
