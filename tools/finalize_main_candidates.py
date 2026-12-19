"""Select the ADMET-qualified Pareto set and create evidence-based report assets."""

import hashlib
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Draw, rdDepictor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skill/screening-report/scripts'))
from verify_main_activity import verify

ACTIVITY = ROOT / 'experiment/activity_main_bace'
OUT = ROOT / 'experiment/final_selection'
EVIDENCE = ROOT / 'skill/screening-report/references/evidence'
TOX = ['AMES', 'Carcinogens_Lagunin', 'ClinTox', 'DILI', 'hERG']
ABSORPTION = ['HIA_Hou', 'Bioavailability_Ma', 'PAMPA_NCATS']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def csv(frame, name):
    frame.to_csv(OUT / name, index=False, encoding='utf-8-sig')


def savefig(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / 'figures' / name, dpi=180, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def structures(frame, id_column, name, columns=2):
    mols = [Chem.MolFromSmiles(s) for s in frame.smiles]
    for mol in mols:
        rdDepictor.Compute2DCoords(mol)
    legends = frame[id_column].tolist()
    # 2D structures are explicit lists, separate from exported real docked 3D poses.
    options = Draw.MolDrawOptions()
    options.legendFontSize = 26
    Draw.MolsToGridImage(mols, molsPerRow=columns, subImgSize=(600, 340),
                        legends=legends, drawOptions=options, useSVG=False).save(OUT / 'figures' / name)


def main():
    verify()
    OUT.mkdir(exist_ok=True)
    (OUT / 'figures').mkdir(exist_ok=True)
    df = pd.read_csv(ACTIVITY / 'main_candidates_integrated.csv')
    eligible = (df.predicted_logS.ge(-4) & df[TOX].lt(0.5).all(axis=1)
                & df[ABSORPTION].ge(0.5).all(axis=1))
    if not eligible.equals(df.admet_project_pass):
        raise ValueError('Recomputed filter differs from integrated ADMET flag')
    pool = df[eligible].copy()
    values = pool[['predicted_pIC50', 'affinity_mode1_kcal_mol', 'cnn_pose_score_mode1']].to_numpy(copy=True)
    # All dimensions are oriented so larger is preferred; this is not a sum.
    values[:, 1] *= -1
    dominated = {}
    for i, row in enumerate(pool.itertuples()):
        dominating = np.all(values >= values[i], axis=1) & np.any(values > values[i], axis=1)
        dominated[row.chembl_id] = pool.loc[dominating, 'chembl_id'].tolist()
    final_ids = {cid for cid, by in dominated.items() if not by}
    df['eligible_after_admet'] = eligible
    df['dominated_by'] = df.chembl_id.map(lambda cid: ';'.join(dominated.get(cid, [])))
    df['final_review_candidate'] = df.chembl_id.isin(final_ids)
    reasons = []
    for row in df.to_dict('records'):
        failed = [k + '>=0.5' for k in TOX if row[k] >= 0.5]
        failed += [k + '<0.5' for k in ABSORPTION if row[k] < 0.5]
        if row['predicted_logS'] < -4:
            failed.append('logS<-4')
        reasons.append(';'.join(failed) if failed else
                       ('pareto_dominated_by:' + row['dominated_by'] if row['dominated_by'] else
                        'qualified_non_dominated_review_candidate'))
    df['selection_reason'] = reasons
    final = df[df.final_review_candidate].sort_values(['predicted_pIC50', 'chembl_id'],
                                                     ascending=[False, True]).copy()
    final.insert(0, 'display_order', range(1, len(final) + 1))
    csv(df, 'selection_audit.csv')
    csv(df[df.eligible_after_admet], 'admet_qualified_candidates.csv')
    csv(final, 'final_main_candidates.csv')
    csv(df.sort_values(['affinity_mode1_kcal_mol', 'chembl_id']), 'all159_by_affinity.csv')
    csv(df.sort_values(['cnn_pose_score_mode1', 'chembl_id'], ascending=[False, True]),
        'all159_by_cnn_pose.csv')

    trace = []
    writer = Chem.SDWriter(str(OUT / 'final_main_docked_mode1.sdf'))
    for row in final.itertuples():
        sdf = ROOT / 'docking_main_bace/outputs' / row.output_sdf
        pose = next(iter(Chem.SDMolSupplier(str(sdf), removeHs=False)))
        if pose is None or not pose.GetConformer().Is3D():
            raise ValueError(f'Invalid 3D docking pose: {sdf}')
        input_mol = Chem.MolFromSmiles(row.smiles)
        if Chem.MolToSmiles(Chem.RemoveHs(pose), isomericSmiles=False) != Chem.MolToSmiles(input_mol, isomericSmiles=False):
            raise ValueError(f'Pose/input connectivity differs: {row.chembl_id}')
        pose.SetProp('_Name', row.chembl_id)
        pose.SetProp('chembl_id', row.chembl_id)
        pose.SetProp('pose_source', sdf.relative_to(ROOT).as_posix())
        pose.SetProp('pose_mode', '1')
        pose.SetProp('predicted_pIC50_RF', str(row.predicted_pIC50))
        writer.write(pose)
        trace.append({'chembl_id': row.chembl_id, 'smiles': row.smiles,
                      'source_pose': sdf.relative_to(ROOT).as_posix(), 'mode': 1,
                      'source_log': ('docking_main_bace/outputs/' + row.log),
                      'source_pose_sha256': sha(sdf)})
    writer.close()
    csv(pd.DataFrame(trace), 'final_pose_trace.csv')

    plt.rcParams.update({'font.family': 'Malgun Gothic', 'axes.unicode_minus': False,
                         'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
    counts = pd.read_csv(EVIDENCE / 'candidate_counts.csv').set_index('stage')['count'].to_dict()
    stages = ['고정 표본', 'Ro5 ≤1', '골격별 선택', '용해도 통과·도킹', '사후 ADMET', '파레토 검토 집합']
    numbers = [counts['fixed_hash_sample'], counts['ro5_pass_le_1'], counts['selected_candidates'],
               len(df), len(pool), len(final)]
    csv(pd.DataFrame({'stage': stages, 'count': numbers}), 'figure1_funnel_data.csv')
    fig, ax = plt.subplots(figsize=(9, 3.6))
    bars = ax.barh(stages[::-1], numbers[::-1], color='#28618c')
    for b, n in zip(bars, numbers[::-1]):
        ax.text(n + 5, b.get_y() + b.get_height()/2, str(n), va='center')
    ax.set_xlim(0, max(numbers)*1.15)
    ax.set_xlabel('화합물 수 (본 과제 범위)')
    savefig(fig, 'fig1_funnel.png')

    fig, ax = plt.subplots(figsize=(8.8, 4.5))
    ax.scatter(df.affinity_mode1_kcal_mol, df.predicted_pIC50, color='#b6bdc4', s=22, label='전체 159개')
    ax.scatter(pool.affinity_mode1_kcal_mol, pool.predicted_pIC50, color='#277da8', s=40, label='ADMET 통과')
    ax.scatter(final.affinity_mode1_kcal_mol, final.predicted_pIC50, marker='*', color='#cc5848', s=130,
               label='최종 검토 집합', zorder=3)
    for row in final.itertuples():
        ax.annotate(str(row.display_order), (row.affinity_mode1_kcal_mol, row.predicted_pIC50),
                    xytext=(5, 6), textcoords='offset points', fontsize=9, fontweight='bold')
    ax.set_xlabel('GNINA mode-1 affinity (kcal/mol; 낮을수록 유리)')
    ax.set_ylabel('RF 예측 pIC50 (높을수록 높은 활성 방향)')
    ax.legend(fontsize=8, loc='lower left')
    savefig(fig, 'fig2_activity_docking.png')

    metrics = pd.read_csv(ACTIVITY / 'model_metrics.csv')
    labels = ['RF', 'ExtraTrees', 'MLP', 'TF-IDF/Ridge', 'ChemBERTa/Ridge']
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
    for ax, key, title in zip(axes, ['MAE', 'R2'], ['MAE (pIC50; 낮을수록 유리)', 'R² (높을수록 유리)']):
        ax.barh(labels[::-1], metrics[key].iloc[::-1], color='#28618c')
        ax.set_xlabel(title)
    savefig(fig, 'fig3_model_metrics.png')

    endpoints = TOX + ABSORPTION + ['BBB_Martins']
    fig, ax = plt.subplots(figsize=(9, max(2.8, len(final)*0.44)))
    im = ax.imshow(final[endpoints].to_numpy(), vmin=0, vmax=1, cmap='viridis', aspect='auto')
    ax.set_xticks(range(len(endpoints)), ['AMES', 'Carcinogen', 'ClinTox', 'DILI', 'hERG', 'HIA', 'Bioavail.', 'PAMPA', 'BBB'], rotation=30, ha='right')
    ax.set_yticks(range(len(final)), final.chembl_id)
    for i, vals in enumerate(final[endpoints].to_numpy()):
        for j, value in enumerate(vals):
            ax.text(j, i, f'{value:.2f}', ha='center', va='center', fontsize=7,
                    color='black' if value > 0.55 else 'white')
    fig.colorbar(im, ax=ax, label='ADMET-AI endpoint 예측값 (0–1)')
    savefig(fig, 'fig4_admet.png')
    structures(final, 'chembl_id', 'fig5_main_structures.png')

    model_columns = [f'predicted_pIC50__{m}' for m in metrics.model]
    fig, ax = plt.subplots(figsize=(8.8, max(2.8, len(final)*0.44)))
    matrix = final[model_columns].to_numpy()
    im = ax.imshow(matrix, aspect='auto', cmap='YlGnBu')
    ax.set_xticks(range(5), labels, rotation=20, ha='right')
    ax.set_yticks(range(len(final)), final.chembl_id)
    for i, vals in enumerate(matrix):
        for j, value in enumerate(vals):
            ax.text(j, i, f'{value:.2f}', ha='center', va='center', fontsize=8)
    fig.colorbar(im, ax=ax, label='모델별 예측 pIC50')
    savefig(fig, 'fig6_model_predictions.png')

    reinvent = pd.read_csv(EVIDENCE / 'final_reinvent_candidates.csv')
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
    axes[0].barh(reinvent.candidate_id.iloc[::-1], reinvent.docking_affinity_kcal_mol.iloc[::-1], color='#28618c')
    axes[0].set_xlabel('mode-1 affinity (kcal/mol)')
    axes[1].barh(reinvent.candidate_id.iloc[::-1], reinvent.docking_cnn_pose_score.iloc[::-1], color='#438978')
    axes[1].set_xlabel('CNN pose score')
    axes[1].set_xlim(0, 1)
    savefig(fig, 'fig7_reinvent_scores.png')
    reinvent['smiles'] = reinvent.canonical_smiles
    structures(reinvent, 'candidate_id', 'fig8_reinvent_structures.png')

    def records(frame):
        return json.loads(frame.to_json(orient='records', force_ascii=False, double_precision=12))

    summary = {
        'status': 'PASS', 'main_docked_n': len(df), 'admet_qualified_n': len(pool),
        'pareto_review_n': len(final), 'final_ids_display_order': final.chembl_id.tolist(),
        'rule': 'Existing logS/ADMET filters, then non-dominated RF pIC50 max / affinity min / CNN pose max',
        'display_order': 'RF pIC50 descending, then ChEMBL ID; not a clinical superiority ranking',
        'input_sha256': sha(ACTIVITY / 'main_candidates_integrated.csv'),
        'pose_kind': 'Actual GNINA output mode 1, preserving original 3D coordinates',
    }
    (OUT / 'selection_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
    packet = {
        'scope': summary, 'project_counts': counts,
        'full_library_counts': pd.read_csv(EVIDENCE / 'full_library_counts.csv').set_index('stage')['count'].to_dict(),
        'example_scope': {'sample': 512, 'representatives': 442, 'solubility_pass': 121},
        'model_metrics': records(metrics), 'activity_run': json.loads((ACTIVITY / 'run_manifest.json').read_text()),
        'final_main_candidates': records(final), 'all_admet_qualified': records(df[df.eligible_after_admet]),
        'docking_top5': records(df.sort_values(['affinity_mode1_kcal_mol', 'chembl_id']).head(5)),
        'activity_top1': records(df.head(1)), 'reinvent_final': records(reinvent),
        'reinvent_counts': json.loads((EVIDENCE / 'reinvent_screen_counts.json').read_text()),
        'redocking': [
            {'target': 'BACE1', 'pdb': '4FM7', 'native': '0UP', 'resolution_A': 1.56,
             'mode1_affinity': -9.74, 'mode1_rmsd_A': 0.22, 'best_rmsd_mode': 1, 'best_rmsd_A': 0.22},
            {'target': 'EGFR', 'pdb': '1M17', 'native': 'AQ4', 'resolution_A': 2.60,
             'mode1_affinity': -7.16, 'mode1_rmsd_A': 8.35, 'best_rmsd_mode': 3, 'best_rmsd_A': 1.24}],
        'redocking_source': 'experiment/structure_validation/week2_structure_selection_redocking.md',
        'fresh_clone_solar_replay': 'NOT_VERIFIED',
        'notes': ['Final selection is post-hoc exploratory, not prospectively validated.',
                  'ADMET thresholds are project rules, not clinical safety guarantees.',
                  'BBB is recorded but not filtered; brain exposure remains unverified.',
                  'Different metrics are not added. Pareto front depends on model precision, not significance.',
                  'Main activity uses fallback regressors, not course-pretrained GNN checkpoints.',
                  'REINVENT sampling had an invalid hash warning; no novelty/clinical superiority claim.'],
    }
    (OUT / 'report_evidence.json').write_text(json.dumps(packet, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(final[['chembl_id', 'predicted_pIC50', 'affinity_mode1_kcal_mol', 'cnn_pose_score_mode1']].to_string(index=False))


if __name__ == '__main__':
    main()
