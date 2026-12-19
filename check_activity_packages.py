mods = ['deepchem', 'chemprop', 'transformers', 'torch', 'rdkit']
lines=[]
for name in mods:
    try:
        m=__import__(name)
        lines.append(f'{name}=OK {getattr(m, "__version__", "") }')
    except Exception as e:
        lines.append(f'{name}=MISSING {type(e).__name__}: {e}')
from pathlib import Path
Path(r'C:\\Users\\DS\\deeplearning\\activity_package_status.txt').write_text('\\n'.join(lines), encoding='utf-8')
