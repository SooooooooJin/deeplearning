from pathlib import Path
import pandas as pd
root = Path(r"C:\\Users\\DS\\Desktop\\딥러닝")
df = pd.read_csv(root / "admet.csv", nrows=5)
keys = ["AMES", "Carcinogens", "ClinTox", "DILI", "hERG", "HIA", "Bioavailability", "PAMPA", "Pgp", "BBB"]
cols = [c for c in df.columns if any(k.lower() in c.lower() for k in keys)]
Path(r"C:\\Users\\DS\\deeplearning\\admet_columns.txt").write_text("\\n".join(cols) + "\\n\\n" + df[cols].to_string(index=False), encoding="utf-8")
