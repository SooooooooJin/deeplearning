from pathlib import Path
import zipfile

desktop = Path(r"C:\\Users\\DS\\Desktop")
targets = [p for p in desktop.rglob("*.zip") if "W13" in p.name or "학생" in p.name or "실습" in p.name]
out = Path(r"C:\\Users\\DS\\deeplearning\\activity_input_listing.txt")
lines = []
for p in targets:
    lines.append(f"ZIP={p}")
    try:
        with zipfile.ZipFile(p) as z:
            lines.extend("  " + n for n in z.namelist()[:500])
    except Exception as e:
        lines.append(f"ERROR={e}")
        continue
    if p.name.startswith("W13"):
        with zipfile.ZipFile(p) as z:
            for name in ["predict.py", "screen.py", "requirements.txt", "experiment/activity.csv", "experiment/solubility.csv"]:
                try:
                    outname = Path(r"C:\\Users\\DS\\deeplearning") / ("activity_input_" + name.replace("/", "_"))
                    outname.write_bytes(z.read(name))
                except KeyError:
                    pass
out.write_text("\\n".join(lines), encoding="utf-8")
