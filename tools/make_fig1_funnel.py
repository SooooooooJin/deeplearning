#!/usr/bin/env python
"""그림 1(본 과제 단계별 후보 수)을 다시 그린다.

단계 이름은 보고서 본문의 표현과 맞춘다. '사후 ADMET' 대신 '도킹 뒤 ADMET' 를 쓴다.
사용: python tools/make_fig1_funnel.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

matplotlib.rcParams["font.family"] = "Malgun Gothic"
matplotlib.rcParams["axes.unicode_minus"] = False

STEPS = [
    ("고정 표본", 512),
    ("Ro5 ≤ 1", 453),
    ("골격별 선택", 450),
    ("용해도 통과·도킹", 159),
    ("도킹 뒤 ADMET", 14),
    ("비지배 검토 집합", 10),
]

OUT = Path(__file__).resolve().parents[1] / "report" / "figures" / "fig1_funnel.png"


def main():
    names = [n for n, _ in STEPS]
    values = [v for _, v in STEPS]
    fig, ax = plt.subplots(figsize=(8.2, 3.1), dpi=200)
    ax.barh(range(len(STEPS)), values, color="#2a6591", height=0.62)
    ax.set_yticks(range(len(STEPS)))
    ax.set_yticklabels(names)
    ax.invert_yaxis()
    ax.set_xlabel("화합물 수 (본 과제 범위)")
    ax.set_xlim(0, max(values) * 1.14)
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    for i, v in enumerate(values):
        ax.text(v + max(values) * 0.012, i, str(v), va="center", fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT)
    print("저장:", OUT)


if __name__ == "__main__":
    main()
