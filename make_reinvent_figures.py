import json
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(r"C:\Users\DS\Desktop\딥러닝")
OUT = ROOT / "figures_reinvent"
OUT.mkdir(exist_ok=True)
VERSION = "REINVENT-final-v1.0 (2026-12-14)"
CSV_SCREEN = r"C:\Users\DS\Desktop\딥러닝\reinvent_screen_predictions.csv"
CSV_AUDIT = r"C:\Users\DS\Desktop\딥러닝\reinvent_screen_audit.csv"
CSV_DOCK = r"C:\Users\DS\Desktop\딥러닝\reinvent_docking_results.csv"
CSV_FINAL = r"C:\Users\DS\Desktop\딥러닝\final_reinvent_candidates.csv"

plt.rcParams.update({"font.size": 10, "axes.titlesize": 13, "axes.labelsize": 10, "figure.dpi": 150, "font.family": "Malgun Gothic"})

def save(fig, name, caption):
    fig.text(0.01, 0.01, f"Caption: {caption}\nVersion: {VERSION}", ha="left", va="bottom", fontsize=7, color="#444")
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.savefig(OUT / f"{name}.png", dpi=300, bbox_inches="tight", facecolor="white")
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight", facecolor="white")
    plt.close(fig)

def main():
    counts=json.loads((ROOT/"reinvent_screen_counts.json").read_text(encoding="utf-8"))
    audit=pd.read_csv(CSV_AUDIT); screen=pd.read_csv(CSV_SCREEN); dock=pd.read_csv(CSV_DOCK); final=pd.read_csv(CSV_FINAL)
    # 1. Funnel
    labels=["Generated\n(output)","Valid &\nunique","Ro5\npass","Solubility\npass","ADMET\npass","Final\npass","Final\n8"]
    vals=[counts["generated"],counts["valid_unique"],counts["ro5_pass"],counts["solubility_pass"],counts["admet_pass"],counts["final_pass"],len(final)]
    fig,ax=plt.subplots(figsize=(9,5),constrained_layout=True); bars=ax.bar(labels,vals,color=["#8da0cb","#66c2a5","#fc8d62","#e78ac3","#a6d854","#ffd92f","#1b9e77"],edgecolor="#333")
    ax.bar_label(bars,fmt="%d"); ax.set_ylabel("Molecules"); ax.set_title("REINVENT screening funnel"); ax.grid(axis="y",alpha=.25)
    save(fig,"fig01_screening_funnel",f"Counts from {ROOT/'reinvent_screen_counts.json'}; audit detail from {CSV_AUDIT}.")
    # 2. Ro5 violations
    ro5=audit[audit["canonical_smiles"].notna() & (audit["canonical_smiles"]!="")].copy(); ro5["ro5_violations"]=pd.to_numeric(ro5["ro5_violations"],errors="coerce")
    fig,ax=plt.subplots(figsize=(7,5),constrained_layout=True); counts_ro5=ro5["ro5_violations"].value_counts().sort_index(); bars=ax.bar(counts_ro5.index.astype(str),counts_ro5.values,color="#66c2a5",edgecolor="#333"); ax.bar_label(bars); ax.set_xlabel("Ro5 violation count"); ax.set_ylabel("Molecules"); ax.set_title("Rule-of-five audit"); ax.grid(axis="y",alpha=.25)
    save(fig,"fig02_ro5_violations",f"Ro5 values from {CSV_AUDIT}; threshold: violations ≤ 1.")
    # 3. Property/activity scatter
    fig,ax=plt.subplots(figsize=(7,5),constrained_layout=True); ax.scatter(screen["pred_logS"],screen["predicted_pIC50"],s=28,c="#9ecae1",alpha=.65,label="screened"); ax.scatter(final["pred_logS"],final["predicted_pIC50"],s=60,c="#d7301f",edgecolor="black",label="final 8"); ax.axvline(-4,color="#555",ls="--",lw=1); ax.set_xlabel("Predicted logS (higher = more soluble)"); ax.set_ylabel("Predicted pIC50 (higher = more active)"); ax.set_title("Solubility–activity view"); ax.legend(frameon=True); ax.grid(alpha=.2)
    save(fig,"fig03_solubility_activity",f"Predictions from {CSV_SCREEN}; final candidates from {CSV_FINAL}.")
    # 4. ADMET pass rates among Ro5-pass set
    endpoints=["AMES","Carcinogens_Lagunin","ClinTox","DILI","hERG","HIA_Hou","Bioavailability_Ma","PAMPA_NCATS"]
    rates=[]
    for e in endpoints:
        x=pd.to_numeric(screen[e],errors="coerce"); rates.append((x.lt(.5).mean()*100) if e in ["AMES","Carcinogens_Lagunin","ClinTox","DILI","hERG"] else (x.ge(.5).mean()*100))
    fig,ax=plt.subplots(figsize=(9,5),constrained_layout=True); bars=ax.barh(endpoints,rates,color=["#d95f02"]*5+["#1b9e77"]*3,edgecolor="#333"); ax.bar_label(bars,fmt="%.0f%%"); ax.set_xlim(0,105); ax.set_xlabel("Pass rate among Ro5-pass molecules (%)"); ax.set_title("ADMET endpoint pass rates"); ax.grid(axis="x",alpha=.25)
    save(fig,"fig04_admet_pass_rates",f"ADMET predictions from {CSV_SCREEN}; toxicity pass uses <0.5 and absorption pass uses ≥0.5.")
    # 5. Docking affinity
    dock["candidate_id"] = "REINVENT_" + dock["generated_index"].astype(int).astype(str).str.zfill(3); d=dock.sort_values("affinity_mode1_kcal_mol"); fig,ax=plt.subplots(figsize=(9,5),constrained_layout=True); bars=ax.bar(d["candidate_id"],d["affinity_mode1_kcal_mol"],color=["#1b9e77" if x in set(final.candidate_id) else "#9ecae1" for x in d.candidate_id],edgecolor="#333"); ax.bar_label(bars,fmt="%.2f",padding=2); ax.set_ylabel("GNINA mode-1 affinity (kcal/mol; lower is better)"); ax.set_title("REINVENT docking affinity"); ax.tick_params(axis="x",rotation=45); ax.grid(axis="y",alpha=.25)
    save(fig,"fig05_docking_affinity",f"Docking values from {CSV_DOCK}; final 8 membership from {CSV_FINAL}.")
    # 6. CNN pose score
    d2=dock.sort_values("cnn_pose_score_mode1",ascending=False); fig,ax=plt.subplots(figsize=(9,5),constrained_layout=True); bars=ax.bar(d2["candidate_id"],d2["cnn_pose_score_mode1"],color=["#1b9e77" if x in set(final.candidate_id) else "#9ecae1" for x in d2.candidate_id],edgecolor="#333"); ax.bar_label(bars,fmt="%.3f",padding=2); ax.set_ylabel("CNN pose score (higher is better)"); ax.set_title("GNINA CNN pose scores"); ax.tick_params(axis="x",rotation=45); ax.grid(axis="y",alpha=.25)
    save(fig,"fig06_cnn_pose_scores",f"CNN pose scores from {CSV_DOCK}; final 8 membership from {CSV_FINAL}.")
    print(f"created={len(list(OUT.glob('*.png')))} png and {len(list(OUT.glob('*.pdf')))} pdf in {OUT}")

if __name__=="__main__": main()
