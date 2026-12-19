import csv, json
from pathlib import Path
from rdkit import Chem

ROOT = Path(r"C:\Users\DS\Desktop\딥러닝")

def main():
    audit = {int(r["generated_index"]): r for r in csv.DictReader((ROOT/"reinvent_screen_audit.csv").open(encoding="utf-8-sig"))}
    dock = list(csv.DictReader((ROOT/"reinvent_docking_results.csv").open(encoding="utf-8-sig")))
    # Eight final candidates: strongest docking affinity among the ten fully screened candidates.
    dock.sort(key=lambda r: float(r["affinity_mode1_kcal_mol"]))
    selected = dock[:8]
    for i, r in enumerate(selected, 1):
        r["final_rank"] = str(i)
        r["candidate_id"] = f"REINVENT_{int(r['generated_index']):03d}"
        a = audit[int(r["generated_index"])]
        r.update({
            "source": "REINVENT4_PubChem_prior",
            "source_row": r["generated_index"],
            "source_smiles": a.get("smiles", ""),
            "canonical_smiles": a.get("canonical_smiles", ""),
            "generated_total": "94",
            "invalid_removed_before_csv": "6 (REINVENT log)",
            "valid_unique": "87",
            "duplicate_removed": "7",
            "ro5_violations": a.get("ro5_violations", ""),
            "ro5_pass": a.get("ro5_pass", ""),
            "admet_pass": a.get("admet_pass", ""),
            "pred_logS": a.get("pred_logS", ""),
            "solubility_pass": a.get("solubility_pass", ""),
            "predicted_pIC50": r.get("predicted_pIC50", ""),
            "activity_model": "Morgan_RF_BACE_fallback",
            "docking_affinity_kcal_mol": r.get("affinity_mode1_kcal_mol", ""),
            "docking_cnn_pose_score": r.get("cnn_pose_score_mode1", ""),
            "docking_status": r.get("status", ""),
            "final_decision": "FINAL_8" if r.get("status") == "success" else "EXCLUDE",
            "decision_rule": "ADMET+solubility pass, then top 8 by GNINA mode-1 affinity",
        })
    fields = ["final_rank","candidate_id","source","source_row","source_smiles","canonical_smiles","generated_total","invalid_removed_before_csv","valid_unique","duplicate_removed","ro5_violations","ro5_pass","admet_pass","pred_logS","solubility_pass","predicted_pIC50","activity_model","docking_affinity_kcal_mol","docking_cnn_pose_score","docking_status","final_decision","decision_rule","output_sdf","log"]
    with (ROOT/"final_reinvent_candidates.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows({k:r.get(k,"") for k in fields} for r in selected)
    # Write an SDF containing exactly the final eight.
    sdf_tmp = Path(r"C:\Users\DS\deeplearning\final_reinvent_candidates.sdf")
    with Chem.SDWriter(str(sdf_tmp)) as writer:
        for r in selected:
            mol = Chem.MolFromSmiles(r["canonical_smiles"])
            mol.SetProp("candidate_id", r["candidate_id"]); mol.SetProp("final_rank", r["final_rank"])
            mol.SetProp("docking_affinity_kcal_mol", r["affinity_mode1_kcal_mol"]); mol.SetProp("cnn_pose_score", r["cnn_pose_score_mode1"])
            writer.write(mol)
    import shutil
    shutil.copy2(sdf_tmp, ROOT/"final_reinvent_candidates.sdf")
    trace = selected[0]
    (ROOT/"final_reinvent_trace_example.json").write_text(json.dumps({
        "candidate_id": trace["candidate_id"],
        "source": trace["source"],
        "source_row": trace["source_row"],
        "source_smiles": trace["source_smiles"],
        "filters": {"valid_unique": True, "Ro5_violations": int(float(trace["ro5_violations"])), "Ro5_pass": trace["ro5_pass"], "ADMET_pass": trace["admet_pass"], "pred_logS": float(trace["pred_logS"]), "solubility_pass": trace["solubility_pass"]},
        "predicted_pIC50": float(trace["predicted_pIC50"]),
        "docking": {"affinity_kcal_mol": float(trace["docking_affinity_kcal_mol"]), "cnn_pose_score": float(trace["docking_cnn_pose_score"]), "status": trace["docking_status"]},
        "final_decision": trace["final_decision"]
    }, indent=2), encoding="utf-8")
    print(f"final_candidates={len(selected)} top_id={trace['candidate_id']} top_affinity={trace['docking_affinity_kcal_mol']}")

if __name__ == "__main__": main()
