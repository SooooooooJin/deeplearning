from pathlib import Path
root=Path(r"C:\\Users\\DS\\Desktop\\딥러닝")
hits=[]
for p in (root/'REINVENT4_PubChem_Prior_Bundle').rglob('*'):
    if p.is_file() and (p.suffix.lower() in {'.toml','.yaml','.yml','.json','.sh','.py','.exe'} or p.name.lower() in {'reinvent','reinvent.exe'}):
        hits.append(f'{p} | {p.stat().st_size}')
Path(r"C:\\Users\\DS\\deeplearning\\reinvent_assets.txt").write_text('\\n'.join(hits), encoding='utf-8')
