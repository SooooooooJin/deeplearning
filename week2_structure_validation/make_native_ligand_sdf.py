"""Transfer RCSB component bond orders onto deposited ligand coordinates."""
from pathlib import Path
import shlex

from rdkit import Chem
from rdkit.Geometry import Point3D

ROOT = Path(__file__).resolve().parent
COMPONENTS = {"4FM7": "0UP", "1M17": "AQ4"}

def component_atoms(cif_path):
    lines = cif_path.read_text(encoding="ascii", errors="replace").splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == "_chem_comp_atom.comp_id")
    header = []
    i = start
    while i < len(lines) and lines[i].strip().startswith("_chem_comp_atom."):
        header.append(lines[i].strip())
        i += 1
    rows = []
    while i < len(lines):
        line = lines[i].strip()
        if not line or line.startswith("#") or line == "loop_" or line.startswith("_"):
            break
        values = shlex.split(line)
        if len(values) == len(header):
            rows.append(dict(zip(header, values)))
        i += 1
    return rows

for pdb_id, comp_id in COMPONENTS.items():
    source = ROOT / f"{comp_id}_ideal.sdf"
    mol = next(m for m in Chem.SDMolSupplier(str(source), removeHs=False) if m is not None)
    mol = Chem.RemoveHs(mol)
    conf = mol.GetConformer()
    rows = component_atoms(ROOT / f"{comp_id}.cif")
    component = {}
    for row in rows:
        aid = row["_chem_comp_atom.atom_id"]
        element = row["_chem_comp_atom.type_symbol"]
        ideal = tuple(float(row[f"_chem_comp_atom.pdbx_model_Cartn_{axis}_ideal"]) for axis in "xyz")
        observed = tuple(float(row[f"_chem_comp_atom.model_Cartn_{axis}"]) for axis in "xyz")
        component[aid] = (element, ideal, observed)

    unused = set(component)
    max_ideal_delta = 0.0
    for atom in mol.GetAtoms():
        idx = atom.GetIdx()
        p = conf.GetAtomPosition(idx)
        xyz = (p.x, p.y, p.z)
        candidates = []
        for atom_name in unused:
            element, ideal, observed = component[atom_name]
            if element != atom.GetSymbol():
                continue
            delta = sum((xyz[k] - ideal[k]) ** 2 for k in range(3)) ** 0.5
            candidates.append((delta, atom_name))
        if not candidates:
            raise RuntimeError(f"No CCD atom match for {pdb_id} RDKit atom {idx} ({atom.GetSymbol()})")
        delta, atom_name = min(candidates)
        if delta > 0.01:
            raise RuntimeError(f"CCD ideal-coordinate mismatch for {pdb_id} atom {idx}: {delta:.4f} A")
        max_ideal_delta = max(max_ideal_delta, delta)
        unused.remove(atom_name)
        atom.SetProp("_TriposAtomName", atom_name)
        x, y, z = component[atom_name][2]
        conf.SetAtomPosition(idx, Point3D(x, y, z))

    out = ROOT / f"{pdb_id}_{comp_id}_native.sdf"
    writer = Chem.SDWriter(str(out))
    writer.write(mol)
    writer.close()
    print(f"{pdb_id} {comp_id}: heavy_atoms={mol.GetNumAtoms()}, CCD ideal match max_delta={max_ideal_delta:.5f} A, output={out.name}")
