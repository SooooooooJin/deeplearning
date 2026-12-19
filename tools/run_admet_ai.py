"""Run ADMET-AI with its official pretrained weights on smiles.csv."""

from pathlib import Path
import sys

import pandas as pd
from admet_ai import ADMETModel


INPUT = Path("smiles.csv")
OUTPUT = Path("admet_predictions.csv")


def main() -> None:
    if not INPUT.exists():
        raise FileNotFoundError(
            f"{INPUT} not found. Create it with a column named 'smiles'."
        )

    data = pd.read_csv(INPUT)
    smiles_col = next((c for c in ("smiles", "SMILES", "mol") if c in data.columns), None)
    if smiles_col is None:
        raise ValueError("smiles.csv must contain one of these columns: smiles, SMILES, mol")

    valid = data[smiles_col].notna() & data[smiles_col].astype(str).str.strip().ne("")
    if not valid.all():
        print(f"Warning: skipping {int((~valid).sum())} empty SMILES row(s).", file=sys.stderr)

    model = ADMETModel()  # official pretrained weights; no training or fine-tuning
    predictions = model.predict(data.loc[valid, smiles_col].astype(str).tolist())
    predictions = predictions.reset_index().rename(columns={"index": smiles_col})

    # Keep the input row order and any input columns, then append predictions.
    result = data.loc[valid].reset_index(drop=True).copy()
    result = pd.concat([result, predictions.drop(columns=[smiles_col], errors="ignore")], axis=1)
    result.to_csv(OUTPUT, index=False)
    print(f"Saved {len(result)} molecule predictions to {OUTPUT}")


if __name__ == "__main__":
    main()
