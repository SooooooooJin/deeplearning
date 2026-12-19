"""Prepare native ligand and ligand-free chain-A receptor PDBs from RCSB files."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENTRIES = {"4FM7": "0UP", "1M17": "AQ4"}

def altloc_ok(line: str) -> bool:
    alt = line[16:17]
    return alt in (" ", "A")

for pdb_id, ligand_id in ENTRIES.items():
    source = ROOT / f"{pdb_id}.pdb"
    lines = source.read_text(encoding="ascii", errors="replace").splitlines()
    receptor = []
    ligand = []
    ligand_serials = set()
    for line in lines:
        if line.startswith("ATOM  ") and line[21:22] == "A" and altloc_ok(line):
            receptor.append(line)
        elif line.startswith("HETATM") and line[17:20].strip() == ligand_id and line[21:22] == "A" and altloc_ok(line):
            ligand.append(line)
            ligand_serials.add(int(line[6:11]))

    if not receptor or not ligand:
        raise RuntimeError(f"Could not extract receptor/ligand for {pdb_id} ({ligand_id})")

    conect = []
    for line in lines:
        if not line.startswith("CONECT"):
            continue
        serials = [int(line[i:i+5]) for i in range(6, len(line), 5) if line[i:i+5].strip()]
        if serials and serials[0] in ligand_serials:
            conect.append(line)

    (ROOT / f"{pdb_id}_receptor.pdb").write_text("\n".join(receptor + ["TER", "END", ""]), encoding="ascii")
    (ROOT / f"{pdb_id}_{ligand_id}_native.pdb").write_text("\n".join(ligand + conect + ["END", ""]), encoding="ascii")
    print(f"{pdb_id}: receptor ATOMs={len(receptor)}, native ligand atoms={len(ligand)}, CONECT={len(conect)}")
