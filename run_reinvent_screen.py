import csv, json
from pathlib import Path
import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Crippen, Descriptors, Lipinski, rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupShuffleSplit
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(r"C:\Users\DS\Desktop\딥러닝")
GEN = ROOT / "reinvent_generated_100.csv"

def desc(m):
    return [Descriptors.MolWt(m), Crippen.MolLogP(m), Lipinski.NumHDonors(m), Lipinski.NumHAcceptors(m), Descriptors.TPSA(m), Lipinski.NumRotatableBonds(m)]

def main():
    raw = pd.read_csv(GEN)
    smiles_col = "SMILES"
    seen = set(); audit = []
    valid_rows = []
    for i, s in enumerate(raw[smiles_col].fillna(""), 1):
        s = str(s).strip(); mol = Chem.MolFromSmiles(s) if s else None
        if mol is None:
            audit.append({"generated_index": i, "smiles": s, "canonical_smiles": "", "status": "excluded", "reason": "invalid_smiles"}); continue
        can = Chem.MolToSmiles(mol, canonical=True)
        if can in seen:
            audit.append({"generated_index": i, "smiles": s, "canonical_smiles": can, "status": "excluded", "reason": "duplicate_canonical_smiles"}); continue
        seen.add(can); valid_rows.append((i, s, can, mol))
        audit.append({"generated_index": i, "smiles": s, "canonical_smiles": can, "status": "valid_unique", "reason": ""})
    df = pd.DataFrame([{"generated_index": i, "smiles": s, "canonical_smiles": c, "mol": m} for i,s,c,m in valid_rows])
    # Ro5: count violations, retain <=1.
    ro5_rows = []
    for r in df.itertuples():
        m = r.mol; mw=Descriptors.MolWt(m); logp=Crippen.MolLogP(m); hbd=Lipinski.NumHDonors(m); hba=Lipinski.NumHAcceptors(m)
        v = int(mw > 500) + int(logp > 5) + int(hbd > 5) + int(hba > 10)
        ro5_rows.append((v, mw, logp, hbd, hba))
    for r, (v,mw,logp,hbd,hba) in zip(df.itertuples(), ro5_rows):
        mask = (df.generated_index == r.generated_index)
        for a in audit:
            if a["generated_index"] == r.generated_index:
                a.update(ro5_violations=v, ro5_pass=v <= 1, mw=mw, logp=logp, hbd=hbd, hba=hba)
                if v > 1: a.update(status="excluded", reason="Ro5_violations_gt_1")
    df = df[[a.get("status") == "valid_unique" and a.get("ro5_pass") for a in audit for _ in [0] if a["generated_index"] in set(df.generated_index)]].copy() if False else df
    keep_ids = {a["generated_index"] for a in audit if a.get("status") == "valid_unique" and a.get("ro5_pass")}
    df = df[df.generated_index.isin(keep_ids)].reset_index(drop=True)
    # ADMET-AI on Ro5-passing unique molecules.
    from admet_ai import ADMETModel
    pred = ADMETModel().predict(df.smiles.tolist()).reset_index().rename(columns={"index":"smiles"})
    ad = pd.concat([df.drop(columns=["mol"]), pred.drop(columns=["smiles"], errors="ignore")], axis=1)
    tox = ["AMES", "Carcinogens_Lagunin", "ClinTox", "DILI", "hERG"]
    absorption = ["HIA_Hou", "Bioavailability_Ma", "PAMPA_NCATS"]
    ad["admet_pass"] = ad[tox].max(axis=1).lt(0.5) & ad[absorption].min(axis=1).ge(0.5)
    # ESOL teaching MLP, trained on the supplied Delaney dataset.
    train = pd.read_csv(ROOT / "experiment" / "delaney-processed.csv")
    tm = [Chem.MolFromSmiles(s) for s in train.smiles]; ok=[m is not None for m in tm]
    X=np.asarray([desc(m) for m in np.asarray(tm,dtype=object)[ok]],dtype=float); y=train.loc[ok,"measured log solubility in mols per litre"].astype(float).to_numpy()
    groups=[MurckoScaffold.MurckoScaffoldSmiles(mol=m) for m in np.asarray(tm,dtype=object)[ok]]
    tr,_=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=13).split(X,y,groups)); model=make_pipeline(StandardScaler(),MLPRegressor(hidden_layer_sizes=(32,16),early_stopping=True,max_iter=1000,random_state=13)); model.fit(X[tr],y[tr])
    ad["pred_logS"] = model.predict(np.asarray([desc(Chem.MolFromSmiles(s)) for s in ad.smiles],dtype=float)); ad["solubility_pass"] = ad.pred_logS.ge(-4); ad["final_pass"] = ad.admet_pass & ad.solubility_pass
    # Attach reason to each audit row.
    lookup = {int(r.generated_index): r for r in ad.itertuples()}
    for a in audit:
        r=lookup.get(a["generated_index"])
        if r:
            a.update(admet_pass=bool(r.admet_pass), solubility_pass=bool(r.solubility_pass), final_pass=bool(r.final_pass), pred_logS=float(r.pred_logS))
            if not r.admet_pass: a["reason"]="ADMET_filter"
            elif not r.solubility_pass: a["reason"]="solubility_logS_lt_-4"
            else: a["reason"]="pass"
    # Activity ranking: scaffold-aware BACE fallback RF, same model family as project.
    bace=pd.read_csv(ROOT/"experiment"/"bace_moleculenet.csv"); bsm=bace["mol" if "mol" in bace.columns else "smiles"].astype(str); bm=[Chem.MolFromSmiles(s) for s in bsm]; bok=[m is not None for m in bm]
    fp=rdFingerprintGenerator.GetMorganGenerator(radius=2,fpSize=2048); BX=np.asarray([fp.GetFingerprintAsNumPy(m) for m in np.asarray(bm,dtype=object)[bok]],dtype=np.float32); by=bace.loc[bok,"pIC50"].astype(float).to_numpy(); rf=RandomForestRegressor(n_estimators=200,random_state=13,n_jobs=-1,min_samples_leaf=2).fit(BX,by)
    ad["predicted_pIC50"] = rf.predict(np.asarray([fp.GetFingerprintAsNumPy(Chem.MolFromSmiles(s)) for s in ad.smiles],dtype=np.float32))
    ad.sort_values(["final_pass","predicted_pIC50"], ascending=[False,False]).to_csv(ROOT/"reinvent_screen_predictions.csv",index=False,encoding="utf-8-sig")
    pd.DataFrame(audit).to_csv(ROOT/"reinvent_screen_audit.csv",index=False,encoding="utf-8-sig")
    top=ad[ad.final_pass].head(10).copy(); top.insert(0,"reinvent_rank",range(1,len(top)+1)); top.to_csv(ROOT/"reinvent_docking_candidates.csv",index=False,encoding="utf-8-sig")
    summary={"generated":len(raw),"invalid":sum(a.get("reason")=="invalid_smiles" for a in audit),"valid_unique":sum(a.get("status")=="valid_unique" for a in audit),"ro5_pass":len(df),"admet_pass":int(ad.admet_pass.sum()),"solubility_pass":int(ad.solubility_pass.sum()),"final_pass":int(ad.final_pass.sum()),"docking_candidates":len(top)}
    (ROOT/"reinvent_screen_counts.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))

if __name__ == "__main__": main()
