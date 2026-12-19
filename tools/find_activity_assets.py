from pathlib import Path

roots = [Path(r"C:\Users\DS\Desktop"), Path(r"C:\Users\DS\deeplearning")]
keys = ("activity", "bace", "gnn", "chemprop", "chemberta", "pytorch", "model")
hits = []
for root in roots:
    for p in root.rglob("*"):
        if p.is_file() and any(k in p.name.lower() for k in keys):
            hits.append(f"{p} size={p.stat().st_size}")
Path(r"C:\Users\DS\deeplearning\activity_asset_search.txt").write_text("\n".join(sorted(set(hits))), encoding="utf-8")
