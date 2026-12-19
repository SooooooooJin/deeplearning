"""Train/evaluate five BACE fallback regressors and predict all main docking IDs.

First run: python tools/run_main_bace_activity.py --source-root <original folder>
Replay from preserved inputs: python tools/run_main_bace_activity.py --output <new folder>
"""

import argparse
import hashlib
import importlib.metadata
import json
import platform
import sys
import time
import warnings
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs
from rdkit.Chem import Crippen, Descriptors, Lipinski, rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold
from sklearn.base import clone
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / 'experiment/activity_main_bace'
REVISION = 'ed8a5374f2024ec8da53760af91a33fb8f6a15ff'
ENCODER = 'DeepChem/ChemBERTa-77M-MLM'
PRIMARY = 'Morgan_RF_baseline'
TOX = ['AMES', 'Carcinogens_Lagunin', 'ClinTox', 'DILI', 'hERG']
ABSORPTION = ['HIA_Hou', 'Bioavailability_Ma', 'PAMPA_NCATS']


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(smiles):
    mol = Chem.MolFromSmiles(smiles)
    require(mol is not None and mol.GetNumHeavyAtoms() > 0, f'Invalid SMILES: {smiles}')
    return Chem.MolToSmiles(mol, canonical=True)


def save_csv(frame, path):
    frame.to_csv(path, index=False, encoding='utf-8-sig')


def prepare_inputs(source, directory):
    directory.mkdir(parents=True, exist_ok=True)
    dock = pd.read_csv(ROOT / 'experiment/docking/main_docking_results.csv')
    require(len(dock) == 159 and dock.chembl_id.is_unique, 'Expected 159 unique docking IDs')
    require(dock.status.eq('success').all(), 'Unsuccessful main docking row')
    sol = pd.read_csv(source / 'solubility.csv')
    admet = pd.read_csv(source / 'admet.csv')
    require(sol.chembl_id.is_unique and admet.chembl_id.is_unique, 'Duplicate source IDs')
    kept = sol[sol.predicted_logS.ge(-4)].copy()
    require(set(kept.chembl_id) == set(dock.chembl_id), 'Solubility/docking ID mismatch')
    require(kept.keep_logS_ge_neg4.astype(str).str.lower().eq('true').all(), 'Bad keep flags')
    kept = kept.sort_values('chembl_id').reset_index(drop=True)
    kept['canonical_smiles'] = kept.smiles.map(canonical)
    require(kept.canonical_smiles.is_unique, 'Duplicate candidate structures')
    admet = admet.copy().set_index('chembl_id').loc[kept.chembl_id].reset_index()
    require(admet.smiles.map(canonical).tolist() == kept.canonical_smiles.tolist(),
            'ADMET/candidate structure mismatch')
    training = pd.read_csv(source / 'experiment/bace_moleculenet.csv',
                           usecols=['mol', 'CID', 'pIC50'])
    for name, frame in [('candidates.csv', kept), ('admet.csv', admet),
                        ('docking.csv', dock), ('bace_training_source.csv', training)]:
        target = directory / name
        require(not target.exists(), f'Input already exists: {target}')
        save_csv(frame, target)


def descriptors(mol):
    return [Descriptors.MolWt(mol), Crippen.MolLogP(mol), Lipinski.NumHDonors(mol),
            Lipinski.NumHAcceptors(mol), Descriptors.TPSA(mol), Lipinski.NumRotatableBonds(mol)]


def embeddings(smiles, cache):
    import torch
    from transformers import AutoModel, AutoTokenizer

    torch.set_num_threads(4)
    torch.manual_seed(13)
    tokenizer = AutoTokenizer.from_pretrained(ENCODER, revision=REVISION, local_files_only=True)
    encoder = AutoModel.from_pretrained(ENCODER, revision=REVISION, local_files_only=True)
    encoder.eval()
    chunks = []
    truncated = []
    for start in range(0, len(smiles), 32):
        batch_smiles = smiles[start:start + 32]
        full = tokenizer(batch_smiles, truncation=False)['input_ids']
        truncated.extend(len(ids) > tokenizer.model_max_length for ids in full)
        batch = tokenizer(batch_smiles, padding=True, truncation=True, return_tensors='pt')
        with torch.inference_mode():
            hidden = encoder(**batch).last_hidden_state
            # Preserve the previous activity fallback's masked mean (special tokens included).
            mask = batch['attention_mask'].unsqueeze(-1)
            chunks.append(((hidden * mask).sum(1) / mask.sum(1).clamp(min=1)).cpu().numpy())
        print(f'ChemBERTa embeddings: {min(start + 32, len(smiles))}/{len(smiles)}', flush=True)
    result = np.concatenate(chunks)
    np.savez_compressed(cache, embeddings=result)
    return result, sum(truncated)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root', type=Path)
    parser.add_argument('--input-dir', type=Path, default=DEFAULT / 'inputs')
    parser.add_argument('--output', type=Path, default=DEFAULT)
    args = parser.parse_args()
    started = time.perf_counter()
    require(not (args.output / 'run_manifest.json').exists(), 'Completed output exists; choose --output')
    if args.source_root:
        prepare_inputs(args.source_root, args.input_dir)
    args.output.mkdir(parents=True, exist_ok=True)
    models_dir = args.output / 'models'
    models_dir.mkdir(exist_ok=True)

    candidate = pd.read_csv(args.input_dir / 'candidates.csv')
    dock = pd.read_csv(args.input_dir / 'docking.csv')
    admet = pd.read_csv(args.input_dir / 'admet.csv')
    require(len(candidate) == 159 and candidate.chembl_id.is_unique, 'Expected 159 candidates')
    require(candidate.canonical_smiles.tolist() == candidate.smiles.map(canonical).tolist(),
            'Candidate canonical structures differ')
    require(set(candidate.chembl_id) == set(dock.chembl_id) == set(admet.chembl_id),
            'Input ID sets differ')
    admet = admet.copy().set_index('chembl_id').loc[candidate.chembl_id].reset_index()
    require(admet.smiles.map(canonical).tolist() == candidate.canonical_smiles.tolist(),
            'ADMET structures differ')

    raw = pd.read_csv(args.input_dir / 'bace_training_source.csv')
    clean = raw.dropna(subset=['mol', 'pIC50']).copy()
    clean['canonical_smiles'] = clean.mol.map(canonical)
    # Collapse canonical duplicates before splitting, averaging any repeated labels.
    training = clean.groupby('canonical_smiles', sort=False, as_index=False).agg(
        smiles=('mol', 'first'), source_id=('CID', 'first'), pIC50=('pIC50', 'mean'))
    training['scaffold'] = training.canonical_smiles.map(
        lambda s: MurckoScaffold.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(s)) or '(acyclic)')
    y = training.pIC50.to_numpy(dtype=float)
    require(np.isfinite(y).all(), 'Nonfinite training labels')
    train, test = next(GroupShuffleSplit(test_size=0.2, random_state=13).split(
        training, y, training.scaffold))
    require(not set(training.scaffold.iloc[train]) & set(training.scaffold.iloc[test]),
            'Train/test scaffolds overlap')
    training['split'] = 'train'
    training.loc[test, 'split'] = 'test'
    save_csv(training, args.output / 'training_split.csv')
    print(f'BACE training: {len(training)}, split: {len(train)}/{len(test)}; candidates: 159', flush=True)

    tm = [Chem.MolFromSmiles(s) for s in training.smiles]
    cm = [Chem.MolFromSmiles(s) for s in candidate.smiles]
    fpgen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
    tfp = [fpgen.GetFingerprint(m) for m in tm]
    cfp = [fpgen.GetFingerprint(m) for m in cm]
    Xfp = np.asarray([fpgen.GetFingerprintAsNumPy(m) for m in tm], dtype=np.float32)
    Cfp = np.asarray([fpgen.GetFingerprintAsNumPy(m) for m in cm], dtype=np.float32)
    Xdesc = np.asarray([descriptors(m) for m in tm], dtype=np.float32)
    Cdesc = np.asarray([descriptors(m) for m in cm], dtype=np.float32)
    candidates_domain = []
    for row, fp in zip(candidate.itertuples(), cfp):
        similarity = DataStructs.BulkTanimotoSimilarity(fp, tfp)
        closest = int(np.argmax(similarity))
        candidates_domain.append({
            'chembl_id': row.chembl_id,
            'exact_training_structure': row.canonical_smiles in set(training.canonical_smiles),
            'scaffold_in_training': (MurckoScaffold.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(row.smiles))
                                     or '(acyclic)') in set(training.scaffold),
            'nearest_training_id': training.source_id.iloc[closest],
            'max_morgan_tanimoto': float(similarity[closest]),
        })
    domain = pd.DataFrame(candidates_domain)
    save_csv(domain, args.output / 'candidate_domain.csv')

    text_model = make_pipeline(TfidfVectorizer(analyzer='char', ngram_range=(2, 5),
                                              min_df=2, max_features=20000), Ridge(alpha=10.0))
    specs = [
        (PRIMARY, RandomForestRegressor(n_estimators=200, random_state=13, n_jobs=4,
                                       min_samples_leaf=2), Xfp, Cfp),
        ('Morgan_ExtraTrees_baseline', ExtraTreesRegressor(n_estimators=200, random_state=13,
                                                          n_jobs=4, min_samples_leaf=2), Xfp, Cfp),
        ('Descriptors_MLP_baseline', make_pipeline(StandardScaler(), MLPRegressor(
            hidden_layer_sizes=(64, 32), max_iter=500, early_stopping=True, random_state=13)), Xdesc, Cdesc),
        ('SMILES_TFIDF_Ridge_baseline', text_model, np.asarray(training.smiles), np.asarray(candidate.smiles)),
    ]
    # Frozen pretrained encoder has no fit on either held-out labels or corpus vocabulary.
    combined, truncated = embeddings(training.smiles.tolist() + candidate.smiles.tolist(),
                                     models_dir / 'chemberta_embeddings.npz')
    specs.append(('ChemBERTa_Ridge_fallback', Ridge(alpha=10.0),
                  combined[:len(training)], combined[len(training):]))
    metrics, predictions, held = [], [], []
    fit_warnings = []
    for name, estimator, X, C in specs:
        print(f'Evaluate and refit: {name}', flush=True)
        tick = time.perf_counter()
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter('always')
            evaluation = clone(estimator).fit(X[train], y[train])
            test_prediction = np.asarray(evaluation.predict(X[test]), dtype=np.float64)
            fitted = clone(estimator).fit(X, y)
            prediction = np.asarray(fitted.predict(C), dtype=np.float64)
        fit_warnings.extend({'model': name, 'warning': str(w.message)} for w in captured)
        require(np.isfinite(test_prediction).all() and np.isfinite(prediction).all(),
                f'Nonfinite predictions: {name}')
        metrics.append({'model': name, 'target': 'BACE1', 'unit': 'pIC50',
                        'train_n': len(train), 'test_n': len(test),
                        'MAE': mean_absolute_error(y[test], test_prediction),
                        'R2': r2_score(y[test], test_prediction),
                        'fit_predict_seconds': time.perf_counter() - tick})
        joblib.dump(fitted, models_dir / f'{name}.joblib', compress=3)
        for i, value in zip(test, test_prediction):
            held.append({'source_id': training.source_id.iloc[i], 'model': name,
                         'observed_pIC50': float(y[i]), 'predicted_pIC50': float(value)})
        for row, value in zip(candidate.itertuples(), prediction):
            predictions.append({'candidate_id': row.chembl_id, 'smiles': row.smiles,
                                'target': 'BACE1', 'target_chembl_id': 'CHEMBL4822',
                                'model': name, 'predicted_pIC50': float(value),
                                'predicted_IC50_nM': float(10 ** (9 - value)),
                                'model_status': 'MoleculeNet_BACE_fallback_not_course_pretrained_GNN',
                                'fit_scope': 'full_BACE_after_scaffold_holdout_evaluation'})
    pred = pd.DataFrame(predictions)
    save_csv(pred, args.output / 'activity_predictions.csv')
    save_csv(pd.DataFrame(metrics), args.output / 'model_metrics.csv')
    save_csv(pd.DataFrame(held), args.output / 'heldout_predictions.csv')

    merged = candidate.merge(dock, on='chembl_id', validate='one_to_one').merge(
        domain, on='chembl_id', validate='one_to_one')
    admet['admet_project_pass'] = (admet[TOX].lt(0.5).all(axis=1)
                                  & admet[ABSORPTION].ge(0.5).all(axis=1))
    admet_fields = ['chembl_id', 'admet_project_pass'] + TOX + ABSORPTION + ['BBB_Martins', 'QED']
    merged = merged.merge(admet[admet_fields], on='chembl_id', validate='one_to_one')
    wide = pred.pivot(index='candidate_id', columns='model', values='predicted_pIC50')
    wide.columns = ['predicted_pIC50__' + name for name in wide.columns]
    merged = merged.merge(wide, left_on='chembl_id', right_index=True, validate='one_to_one')
    merged['primary_activity_model'] = PRIMARY
    merged['predicted_pIC50'] = merged['predicted_pIC50__' + PRIMARY]
    merged['predicted_IC50_nM'] = 10 ** (9 - merged.predicted_pIC50)
    merged = merged.sort_values(['predicted_pIC50', 'chembl_id'], ascending=[False, True])
    merged.insert(0, 'activity_rank', range(1, len(merged) + 1))
    require(len(merged) == 159 and not merged.isna().any().any(), 'Incomplete integrated table')
    require(len(pred) == 159 * 5 and not pred.duplicated(['candidate_id', 'model']).any(),
            'Incomplete prediction coverage')
    save_csv(merged, args.output / 'main_candidates_integrated.csv')
    save_csv(merged.head(20), args.output / 'top20_by_activity.csv')

    manifest = {
        'status': 'PASS', 'completed_utc': datetime.now(timezone.utc).isoformat(),
        'elapsed_seconds': time.perf_counter() - started, 'command': sys.argv,
        'python': sys.version, 'platform': platform.platform(),
        'versions': {name: importlib.metadata.version(name) for name in
                     ['numpy', 'pandas', 'rdkit', 'scikit-learn', 'torch', 'transformers']},
        'script_sha256': digest(Path(__file__)),
        'inputs_sha256': {p.name: digest(p) for p in sorted(args.input_dir.glob('*.csv'))},
        'outputs_sha256': {p.name: digest(p) for p in sorted(args.output.glob('*.csv'))},
        'training_raw_n': len(raw), 'training_unique_n': len(training),
        'canonical_duplicates_collapsed': len(clean) - len(training),
        'train_n': len(train), 'test_n': len(test), 'scaffold_overlap': 0,
        'candidate_n': len(candidate), 'models': [s[0] for s in specs],
        'prediction_n': len(pred), 'primary_model': PRIMARY,
        'primary_selection': 'Fixed from previous held-out evidence before this run',
        'candidate_exact_training_overlap_n': int(domain.exact_training_structure.sum()),
        'candidate_seen_scaffold_n': int(domain.scaffold_in_training.sum()),
        'admet_project_pass_n': int(merged.admet_project_pass.sum()),
        'chemberta': {'model': ENCODER, 'revision': REVISION,
                     'pooling': 'attention-mask mean including special tokens; encoder frozen',
                     'truncated_sequences': truncated, 'device': 'cpu'},
        'warnings': fit_warnings,
        'limitations': ['Fallback regressors, not course-pretrained GNN checkpoints',
                        'Predictions and docking are not experimental potency',
                        'Single scaffold holdout; early-stopping validation is internal/random',
                        'Structural similarity is context, not calibrated uncertainty',
                        'IC50 nM is a transform of predicted pIC50, not a separate measurement',
                        'Activity and docking rankings are separate; no combined score'],
    }
    (args.output / 'run_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                                                 encoding='utf-8')
    print(pd.DataFrame(metrics)[['model', 'MAE', 'R2']].to_string(index=False), flush=True)
    print(json.dumps({key: manifest[key] for key in ['status', 'candidate_n', 'prediction_n',
          'candidate_exact_training_overlap_n', 'admet_project_pass_n', 'elapsed_seconds']}, indent=2), flush=True)


if __name__ == '__main__':
    main()
