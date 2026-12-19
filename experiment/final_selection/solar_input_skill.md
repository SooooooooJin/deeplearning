---
name: screening-report
description: 딥러닝 기말 과제, BACE1·EGFR 가상 스크리닝, 주차별 수행 내용, 결과 검산 및 Solar Pro 4 보고서 재생성 요청에 사용한다. 실제 입력·모델·도킹·REINVENT 결과를 근거 파일로 추적한다.
---

# 딥러닝 기말 프로젝트 — 수행 기록과 보고서 재생 스킬

갱신일: 2026-12-19. 프로젝트 루트: `C:/Users/DS/deeplearning`.
목적: 대화 기록 없이도 실제로 한 과제의 입력, 계산법, 결과, 한계와 남은 일을 설명하고 한국어 보고서를 재생성한다.
보고서의 수치·방법·문체를 바꿀 때는 먼저 이 스킬을 고친 뒤 재생성한다.

## 1. 시작 순서와 근거 우선순위

1. 이 문서 전체와 `references/project-record.md`를 읽는다. 아래 프로젝트 경로는 모두 루트 기준이다.
2. `python skill/screening-report/scripts/verify_evidence.py`로 등록 형식, 보존한 집계, 실제 로컬 CSV·SDF·로그를 검산한다.
3. 원래 작업 폴더까지 검산하려면 `python skill/screening-report/scripts/verify_evidence.py --source-root "C:/Users/DS/Desktop/딥러닝"`을 실행한다.
4. 원시 CSV·SDF·로그 → 실행 코드/평가 지표 → 이 스킬에 보존한 기록 → 과거 인계서/기존 보고서 순서로 판단한다.
5. `references/evidence/`는 2026-12-19에 원본을 읽어 옮긴 소규모 집계·평가·후보 기록이다. 원자료 전체의 사본이나 새 실행 결과로 취급하지 않는다.
6. 숫자가 바뀌면 실행 범위·입력·모델·날짜를 확인한다. 아래 검산 기준을 새 데이터에 맞추려고 조용히 수정하지 않는다.

## 2. 가장 먼저 구분할 세 가지 계산 범위

| 범위 | 실제 수행 흐름 | 근거 |
|---|---|---|
| 수업 견본 재현 | 전체 2,897,819행 → 고정 표본 512 → 유효·고유 512 → Ro5 위반 ≤1 통과 453 → 골격당 1개 대표 442 → 예측 logS ≥−4 통과 121 | `HANDOFF_2026-11-25.md`, `tools/activity_input_screen.py`, `tools/activity_input_predict.py`, `experiment/screening/activity_input_experiment_solubility.csv` |
| 본 과제 후보·주 도킹 | 같은 고정 표본 512 → Ro5 통과 453 / 제외 59 → Murcko 그룹 442 → 그룹당 최대 3개로 후보 450 → 용해도 통과 159 → 주 도킹 성공 159 | `references/evidence/candidate_counts.csv`, `solubility_model_metrics.csv`, `experiment/docking/main_docking_results.csv` |
| 전체 라이브러리 정리 별도 실행 | 전체 2,897,819 → 유효 2,897,804 / invalid 15 → 고유 2,897,639 / 중복 제거 165 → Ro5 통과 2,501,910 / 제외 395,729 | `references/evidence/full_library_counts.csv` |

**453은 ‘Ro5 위반 ≤1 통과’이고, 59는 ‘위반 >1 제외’다.** ‘453개가 하나 이상 위반, 59개가 무위반’이라는 기존 문장은 원자료와 맞지 않는다.
442는 골격 그룹 수이며 견본에서만 대표 분자 수와 같다. 본 과제의 선택 분자 수는 450이다.
121과 159는 입력 후보 집합과 학습 후 예측 방식이 다른 별도 실행 결과다. `121 → 159`라는 단일 깔때기를 만들지 않는다.
배포 파일 행 수는 2,897,819이며 웹사이트의 다른 시점 총 화합물 수와 바꿔 쓰지 않는다.

## 3. 1주차 — 환경과 질병·표적 선정

- 기간 계획: 2026-11-16~12-20. 제출 폴더는 `experiment/`, `skill/`, `report/`.
- OpenCode 1.19.5, Upstage `upstage/solar-pro4` 연결 및 간단 호출 `SOLAR_OK`가 인계서에 기록되어 있다. 최종 보고서 전체가 Solar로 생성됐다는 증거와는 구분한다.
- 일반 Python은 `C:/Users/DS/miniforge3/python.exe`; 확인 기록은 pandas 3.1.1, RDKit 2026.09.2, PyTorch 2.15.0+cpu, Chemprop 2.3.1, transformers 5.22.1. DeepChem은 당시 미설치였다. 현재 환경 검증으로 표현하지 않는다.
- Docker Desktop/Engine 확인 기록은 4.90.0 / 29.7.2, GNINA 이미지는 `gnina/gnina:v1.3.3`, 바이너리는 `master:6fe1ce2`이다.
- ChEMBL은 후보 ID·SMILES·실험 bioactivity·assay·문헌을 연결하는 데이터 출처다.

| 역할 | 질병/적응증 | 단백질 식별자 | 방향 | 구조 |
|---|---|---|---|---|
| 실제 주 도킹 표적 | 알츠하이머병 | BACE1; UniProt P56817; CHEMBL4822 | 억제 | 4FM7, 인간, 보고된 변이 없음, 1.56 Å, 리간드 0UP (Compound 14g) |
| 비교·백업 표적 | EGFR 변이 양성 비소세포폐암(NSCLC) | EGFR; UniProt P00533; CHEMBL203 | 억제 | 1M17, 인간 WT kinase domain, 2.60 Å, AQ4=erlotinib |

질병→단백질→조절 방향→구조→출처를 한 표로 쓴다. `EGFR`로 표기한다.
BACE1 억제제의 효과 부족·안전성 문제에 따른 임상개발 중단 이력을 한계로 명시한다.
1M17의 WT 구조 검증을 EGFR 변이 특이적 효능으로 확대하지 않는다.
과거 인계서의 ‘EGFR 권장’과 실제 후속 작업의 ‘BACE1 4FM7 사용’을 혼동하지 않는다.

근거: `experiment/target/target_evidence.md`, `docs/target_evidence.md`, `experiment/structure_validation/week2_structure_selection_redocking.md`.
표적 근거 문서의 ‘BACE1 구조 미확정’은 2주차 선택 이전 상태다.

출처(기존 기록의 확인일 2026-11-27; 새로 열지 않았다면 오늘 재검증했다고 쓰지 않는다):
- BACE1: https://www.uniprot.org/uniprot/P56817.html
- 임상 한계: https://pubmed.ncbi.nlm.nih.gov/38943390/
- EGFR: https://www.uniprot.org/uniprotkb/EGFR_HUMAN
- 질병 맥락: https://www.cancer.gov/types/lung/hp/non-small-cell-lung-treatment-pdq
- 구조: https://www.rcsb.org/structure/4FM7 및 https://www.rcsb.org/structure/1M17

## 4. 2주차 — 구조 준비와 native ligand 재도킹

실행일 2026-11-27. `experiment/structure_validation/`과 `week2_structure_validation/`에 PDB·CIF·SDF·로그 및 준비 코드를 보존했다.

1. PDB chain A의 ATOM 레코드로 receptor를 만들고 ligand·물·그 밖의 HETATM을 제외했다.
2. 4FM7/0UP, 1M17/AQ4를 각각 분리했다. CCD 결합 차수와 결정 좌표를 대응시켜 native SDF를 만들었다.
3. native ligand autobox, seed `20261127`, exhaustiveness `8`, num_modes `9`, CNN scoring disabled로 재도킹했다.
4. score-only 출력으로 heavy-atom 순서를 대응시키고 대칭 등가 원자 매칭을 고려한 결정 자세 대비 RMSD를 계산했다. 성공 기준은 heavy-atom RMSD ≤2 Å다.

| 구조 | mode 1 affinity (kcal/mol) | mode 1 RMSD | 최저 RMSD mode | 판정 |
|---|---:|---:|---|---|
| BACE1 4FM7/0UP | −9.74 | 0.22 Å | mode 1, 0.22 Å | 최상위 pose 복원 |
| EGFR 1M17/AQ4 | −7.16 | 8.35 Å | mode 3, 1.24 Å; affinity −6.93 | 9개 중 native-like pose 존재, 최상위 pose는 실패 |

재도킹 점수가 좋다는 이유만으로 성공 처리하지 않는다. EGFR mode 1 성공이라고 쓰지 않는다.
당시 컨테이너 GPU 미인식으로 CNN을 껐으며, 이 실행에 CNN 점수를 붙이지 않는다.
수용체 protonation·tautomer·물·보조인자 처리를 종합 검증한 것은 아니다.

## 5. 3주차 — 구조 필터·골격·활성·용해도·ADMET

### 5.1 RDKit 구조 필터와 Murcko 선택

- 입력: `chembl_37_id_smiles.zip` 안 TSV의 `chembl_id`, `smiles`.
- 견본 표본: `sha256('w13:' + chembl_id)` 순으로 512개. 유효 구조·canonical SMILES 중복을 점검한다.
- Ro5 위반은 `MW >500`, `MolLogP >5`, `HBD >5`, `HBA >10`을 각각 1로 더한 수다. **≤1을 남긴다.**
- Bemis–Murcko 골격을 쓰고 무고리는 `(acyclic)`으로 기록한다.
- 견본은 골격당 1개. 대표 첫 3개는 `CHEMBL496737`, `CHEMBL5289226`, `CHEMBL1989550`이며 약효 상위 3개라는 뜻이 아니다.
- 본 과제는 그룹 내 위반 수 오름차순→ChEMBL ID순으로 최대 3개, 최종 출력은 scaffold→ID순이다. 442개 그룹에서 450개를 선택했다.
- 전체 라이브러리 Ro5 실행과 512 표본 실행의 분모를 분리한다. 전체 데이터 scaffold 상위 3개를 뽑은 별도 예비 작업과도 구분한다.

### 5.2 ESOL 용해도 모델

- 입력 특성 6개: MW, MolLogP, HBD, HBA, TPSA, rotatable bonds.
- Delaney/ESOL 데이터 1,128개, Murcko `GroupShuffleSplit(test_size=0.2, random_state=13)`: train 1,025 / test 103.
- StandardScaler→MLPRegressor `(32,16)`, early_stopping=True, max_iter=1000, random_state=13.
- held-out MAE `0.7004056301369119` logS 단위. 그룹 overlap 0 기록은 split 집합 검사이며 모든 전처리/평가의 완전한 누수 부재 증명으로 확대하지 않는다.
- 출력 logS=`log10(mol/L)`, 높을수록 예측 용해도가 높다. 판정은 `>= -4`이며 경계값 부근은 불확실하다.
- 견본: train split으로 학습한 모델로 대표 442개 예측, `pred_logS` 및 0/1 flag, 통과 121.
- 본 과제: split 평가 후 전체 ESOL로 재학습하여 450개 예측, `predicted_logS` 및 True/False flag, 통과 159.
- `experiment/screening/activity_input_experiment_solubility.csv`는 **견본 442개**다. 본 과제 450행 `solubility.csv`와 같은 파일로 간주하지 않는다.

### 5.3 BACE 활성 모델과 ChemBERTa 실습

수업 사전학습 GNN 3종의 checkpoint 확보·실행은 확인되지 않았다. 실제 결과는 MoleculeNet BACE 기반 **대체 회귀 모델**이다.
BACE 1,513개, Murcko train 1,266 / test 247, scaffold overlap 0 기록. 출력은 예측 pIC50이며 클수록 높은 활성 방향이다.

| 실제 모델 | 입력/설정 | test MAE (pIC50) | test R² |
|---|---|---:|---:|
| Morgan_RF_baseline | radius 2, 2048 bits; RF 200 trees, min_samples_leaf=2, seed 13 | 0.59118 | 0.67656 |
| Morgan_ExtraTrees_baseline | 같은 Morgan; ExtraTrees 200 trees, seed 13, min_samples_leaf=2 | 0.68478 | 0.49340 |
| Descriptors_MLP_baseline | 6 특성; StandardScaler+MLP (64,32), max_iter=500, early stopping, seed 13 | 0.83665 | 0.35288 |
| SMILES_TFIDF_Ridge_baseline | 문자 2~5그램, min_df=2, max_features=20000; Ridge alpha=10 | 0.89616 | 0.32436 |
| ChemBERTa_Ridge_fallback | DeepChem/ChemBERTa-77M-MLM masked mean embedding + Ridge alpha=10 | 0.87255 | 0.37451 |

원본 `activity.csv`는 **3개 후보×5개 모델=15행**이며 450/159개 전원의 활성 예측이 아니다.
보존본: `references/evidence/activity.csv`, `activity_model_metrics.csv`, `split_leakage_audit.csv`.
`predicted_IC50_nM = 10^(9-pIC50)`는 동일 예측의 단위 변환이며 실측 IC50가 아니다.
TF-IDF vocabulary를 split 전에 fit한 코드와 학습 데이터 중복 제거 범위 등 평가 한계를 유지한다.
Chemprop 설치/입력 점검만으로 학습된 Chemprop 활성 모델을 실행했다고 쓰지 않는다.

#### 2026-12-19 보완 — 주 도킹 159개 전체 활성 예측

- 실제 새 실행: `tools/run_main_bace_activity.py`. 결과 기준 경로는 `experiment/activity_main_bace/`다.
- `activity_predictions.csv`: 주 도킹 ID 159개×위 대체 모델 5종=795행. 원본 3개 후보 실습과 별도 실행이다. 현재 주 후보의 활성 결과는 이 새 파일을 사용한다.
- BACE 원자료 1,513개를 canonical SMILES로 중복 검사한 뒤 scaffold split train 1,266/test 247, 골격 겹침 0. canonical 중복 0. 각 모델은 holdout 평가 후 전체 1,513개로 새로 fit해 후보를 예측했다.
- RF를 기존 평가 근거에 따라 주 모델로 고정했다. 새 holdout MAE/R²: RF 0.591177/0.676559, ExtraTrees 0.684784/0.493402, MLP 0.836655/0.352876, TF-IDF/Ridge 0.894585/0.326614, ChemBERTa/Ridge 0.872552/0.374510. 정확한 값은 새 `model_metrics.csv`를 읽는다.
- 새 TF-IDF는 평가 시 어휘를 train에만 fit한다. 기존 표의 TF-IDF 지표와 수치가 다른 이유이며 이전 결과를 덮어쓰지 않는다.
- ChemBERTa revision `ed8a5374f2024ec8da53760af91a33fb8f6a15ff` 고정, frozen encoder, attention-mask mean(특수 토큰 포함), CPU batch 32. 이 실행의 truncation 0. CCO 실습의 특수 토큰 제외 pooling과 구분한다.
- `main_candidates_integrated.csv`: 159개에 대해 구조·주/모델별 pIC50·예측 IC50(nM)·logS·도킹 두 점수·주요 ADMET·원래 pose/log 경로를 ID로 결합한 표다. 주 RF pIC50 내림차순, 동점 ID 오름차순이다. `top20_by_activity.csv`는 이 표의 앞 20행이며 최종 20개 선정이 아니다.
- 활성 단독 1위 `CHEMBL4762239`: RF pIC50 6.734643, 환산 IC50 약 184.23 nM, mode-1 affinity −8.38, CNN pose 0.5663. 기존 프로젝트 ADMET 기준은 탈락이다. 예측 활성만으로 최종 후보로 선언하지 않는다.
- 도킹 affinity 1위 `CHEMBL1186358`: RF pIC50 5.922343, 약 1,195.80 nM, 활성 순위 34. 서로 다른 척도의 순위가 다르다는 근거로 쓰며 합산 점수는 만들지 않았다.
- 학습 데이터와 후보의 canonical 구조 일치 0/159, 학습에 있는 골격 5/159. `candidate_domain.csv`의 최근접 Morgan Tanimoto는 적용 범위 참고이며 신뢰구간·예측 정확도 보증이 아니다.
- 159개 모두 ADMET 원본과 구조/ID가 대응하며 기존 프로젝트 ADMET 기준 통과는 14개다. 활성 임계값으로 새 탈락·합격을 정한 것은 아니다.
- `inputs/`에 159개 후보·ADMET·도킹과 BACE 학습 원자료 3개 필드(mol, CID, pIC50)를 보존했다. `training_split.csv`, `heldout_predictions.csv`, `run_manifest.json`에서 split·평가 예측·버전·입출력 SHA-256을 확인한다.
- 검산: `python skill/screening-report/scripts/verify_main_activity.py`; 로컬 모델 재로드까지는 `--check-models`. 후자는 로컬 `models/*.joblib`, `chemberta_embeddings.npz`를 필요로 하며 이 재생성 가능한 파일은 Git에서 제외한다. `verify_evidence.py`에도 기본 표/집합/평가 검산을 연결했다.
- 재실행: `python tools/run_main_bace_activity.py --output "<새 결과 폴더>"`. 기본 보존 입력을 사용하며 고정 revision의 Hugging Face 모델이 로컬 캐시에 있어야 한다. 159개 활성 보완은 완료됐지만 기존 DOCX/PDF에 반영된 것은 아니다.

별도 ChemBERTa CCO 실습: `tools/save_chemberta_embedding.py`가 모델 revision `ed8a5374f2024ec8da53760af91a33fb8f6a15ff`를 고정하고 특수 토큰 제외 mean embedding·token embeddings·모든 hidden states를 XLSX로 저장했다.
`chemberta_CCO_embedding.xlsx`, `_row.xlsx`, `_column.xlsx`는 표현 학습 확인 산출물이다. 위 활성 회귀의 pooling 방식·revision 고정 여부와 구분한다.

### 5.4 ADMET-AI

- `tools/run_admet_ai.py`: 공식 pretrained ADMETModel로 SMILES 예측, 추가 학습 없음.
- 로컬 `experiment/screening/smiles.csv`, `admet_predictions.csv`는 **CCO, benzene, aspirin 3개 데모**다. 본 과제 전체 ADMET 근거로 재사용하지 않는다.
- 본 과제 원본은 별도 작업 폴더의 `admet.csv`, `admet_screen_audit.csv`, `final_candidates.csv`다.
- 프로젝트 필터: AMES, Carcinogens_Lagunin, ClinTox, DILI, hERG 모두 `<0.5`; HIA_Hou, Bioavailability_Ma, PAMPA_NCATS 모두 `>=0.5`; 용해도 `>=−4`.
- 위 기준을 합친 소규모 후보는 14개였다. 이 목록과 병렬 시험 12개, 용해도 기준 주 도킹 159개는 서로 다른 실행이다.
- endpoint 양성의 의미·단위·방향을 확인한다. 연속 회귀 endpoint나 DrugBank percentile에 확률 0.5 기준을 적용하지 않는다.
- 예측값은 실험 안전성·흡수·BBB 통과의 확정값이 아니다. BACE1 후보의 뇌 노출은 별도 평가가 필요하다.

## 6. 4주차 — 병렬 GNINA와 주 도킹

### 6.1 병렬 소규모 시험

- 14개 소규모 후보 중 12개를 6개씩 worker 1/2에 배정.
- seed `20261214`, exhaustiveness 8, num_modes 3, native autobox_add 4, `--cnn_scoring none --no_gpu`.
- 입력 12 = 성공 12 + 실패 0, 중복 ID 0. 기록: `references/evidence/parallel_docking_audit.json`.
- 직렬 대비 시간·메모리·동일성 비교 결과는 이 JSON에 없다. ‘병렬 가속/직렬 동등성 입증’으로 쓰지 않는다.

### 6.2 본 과제 159개 도킹

- receptor `4FM7_receptor.pdb`, box 기준 `4FM7_0UP_native.sdf`, `--autobox_add 4`.
- 리간드 SMILES→AddHs→EmbedMolecule(randomSeed=13, useRandomCoords=True)→UFF 최대 100회→SDF.
- GNINA v1.3.3, `--seed 20261214 --exhaustiveness 8 --num_modes 3 --cnn fast --cnn_scoring rescore`; 실행 스크립트는 GPU 요청과 worker 2개를 사용했다.
- 주 인덱스 `experiment/docking/main_docking_results.csv`; 루트 `main_docking_results.csv`와 값이 같은지 확인한다.
- 컬럼: chembl_id, worker, status, returncode, affinity_mode1_kcal_mol, cnn_pose_score_mode1, output_sdf, log.
- 159행 성공, 실패 0, worker 1=80 / worker 2=79, 중복 ID 0을 재집계한다. `failures.csv`가 헤더만 있어도 실패 0의 근거로 보존한다.
- `finalize_main_docking.py`는 로그·SDF로 returncode를 재구성하므로 모든 0을 원래 프로세스 종료 코드 직접 기록이라고 단정하지 않는다.
- 결과 파일은 `docking_main_bace/outputs/`, `main_docking_outputs/`에 있다. 작은 시험은 `docking_work_bace/outputs/`, `parallel_outputs/`에 있다.
- 대표는 **출력 mode 1**이다. CNN rescore 시 mode 번호를 affinity 정렬 순서라고 가정하지 않는다.
- affinity는 kcal/mol, 낮을수록 유리한 점수 방향; CNN pose score는 별도 0~1 점수. CNN affinity는 또 다른 열이다. 세 척도를 혼동·합산하지 않는다.
- affinity 단독 최상위 확인 예: `CHEMBL1186358`, −9.24 kcal/mol, CNN pose `0.6991`; 대응 `worker1_CHEMBL1186358.log/.sdf`로 역추적한다.
- 전체 성공 표와 affinity 오름차순 표, CNN pose 내림차순 표를 독립적으로 만든다. 동점은 ID순으로 고정한다.
- 입력 ID 집합 = 성공 ID 집합 ∪ 실패 ID 집합, 교집합 공집합을 검사한다. 로그가 실패한 것을 낮은 활성으로 분류하지 않는다.

### 6.3 2026-12-19 통합 후속 검토 후보 선정 규칙

실행 전에 정한 규칙: 주 도킹 159개 중 logS ≥−4 및 기존 프로젝트 ADMET 기준(5개 독성 endpoint <0.5, 3개 흡수 endpoint ≥0.5)을 모두 통과한 집합에서 RF pIC50 최대화·mode-1 affinity 최소화·CNN pose 최대화의 **비지배(Pareto) 집합**을 남긴다. 후보 B가 A보다 세 지표 모두 불리하지 않고 적어도 하나에서 더 좋으면 B가 A를 지배한다. 정수 개수를 맞추려고 임계값·가중합을 추가하지 않는다. 비교는 CSV 원래 정밀도로 하며 통계적 유의성 판정이 아니다.

`tools/finalize_main_candidates.py`가 `experiment/final_selection/` 아래 159개 판정 audit, ADMET 통과 전체 표, 최종 검토 집합, ID/pose 추적표, 구조 SDF, 그림 원자료를 만든다. 표시 순서는 RF pIC50 내림차순→ID 오름차순이며 임상적 우열 순위가 아니다. BBB는 별도 참고값으로 유지한다. 신규 필터나 효능 판정을 도입하지 않는다. SDF는 실제 출력 mode-1 pose를 사용하고 SMILES 구조 목록과 구분한다. 확정 개수·ID는 실행 후 CSV와 독립 검산을 통과한 값만 기록한다.

실행 결과는 ADMET 통과 14개 중 비지배 10개다. 표시 순서: CHEMBL3094059, CHEMBL3474286, CHEMBL4534315, CHEMBL2270423, CHEMBL4544438, CHEMBL481856, CHEMBL3742157, CHEMBL1353032, CHEMBL4522660, CHEMBL1456364. 10개 전부가 강한 활성 후보라는 뜻이 아니며 낮은 RF pIC50의 물질도 다른 지표와 상충해 남는다. CHEMBL3474286은 pIC50 6.085596 / affinity −7.13 / CNN pose 0.7346으로 균형을 보여주는 예시일 뿐 확정 최우수는 아니다. 활성 단독 1위 CHEMBL4762239와 affinity 단독 1위 CHEMBL1186358은 기존 ADMET 기준 탈락이다.

과거 소규모 ADMET 14개 실행과 주 도킹 159개 실행의 수행 이력은 구분하지만, **이번 분석은 주 도킹 159개 각각을 ADMET 원본과 ID·구조로 연결해 사후 통과 14개를 재계산한 것**이다. 따라서 현재 `159 도킹→14 사후 ADMET 통과→10 비지배 검토`는 검증된 부분집합 흐름이다. 이를 서로 관계없는 집합이라거나 한 흐름으로 표시할 수 없다고 쓰지 않는다. ADMET가 주 도킹 전에 적용돼 14개만 도킹됐다는 설명도 틀리다.

문체 검수: 보고서에는 편집 지시를 옮긴 “~라고 쓰지 않는다”, “이 절은 ~만 다룬다”, “긴 목록 대신 원칙만 명시한다” 등의 메타 문장을 넣지 않는다. 견본과 본 과제는 **같은 Bemis–Murcko 골격 알고리즘**을 쓰고 그룹당 대표 수/선택 규칙이 다르다. 이번 159개 활성 보완은 실제 재학습·예측까지 완료한 새 실행이며 단순히 기존 결과 일관성만 검사한 것으로 축소하지 않는다. 로컬 새 Solar 본문 생성, 수치/표 검산, 새 clone 전체 재생은 서로 다른 상태다.

보고서 새 생성은 위 선정 결과와 `activity_main_bace/`의 새 지표를 사용한다. Solar Pro 4 호출 증거·생성 본문·입력 근거를 보존하고 표와 그림은 검산한 실제 CSV에서 코드로 생성한다. 새 clone 검증과 로컬 새 Solar 세션 생성은 별도 상태다.

## 7. 4주차 확장 — REINVENT 생성·재필터·도킹

- REINVENT 4.8.24, 별도 `reinvent4` 환경(Python 3.11.18, torch 2.12.0+cpu, RDKit 2026.09.1), CPU sampling.
- 설정: `reinvent_sampling_100.toml`, PubChem prior, num_smiles=100, unique_molecules=true, randomize_smiles=true. 설정에 명시적인 sampling seed가 없어 동일 분자 재생성을 보장하지 않는다.
- 로그: 100 요청 → sanitize invalid 6 제거 → CSV 94행 → canonical 중복 7 제거 → 유효·고유 87 → Ro5 통과 87.
- 87개 중 ADMET 통과 10, 용해도 통과 41, **교집합 10**, 도킹 후보 10. 41개를 ADMET 통과 10개 다음 단계 숫자로 연결하지 않는다.
- 생성 로그에 prior `invalid hash` 오류가 있으나 sampling은 완료됐다. 이를 모델 무결성 검증 성공으로 쓰지 않는다. 이 상태와 원래 로그를 보존하고 공식 prior로 재검증할 때 기록한다.
- 용해도는 ESOL split train 모델, 활성은 Morgan RF BACE fallback(RF 200, seed 13, min_samples_leaf 2, Morgan radius 2/2048)을 사용했다.
- 도킹은 본 과제와 같은 4FM7/native autobox_add 4, seed 20261214, 3 modes, CNN fast/rescore. 결과와 로그: `reinvent_docking/outputs/`.
- 최종 규칙: 필터 교집합 도킹 10개 중 mode-1 affinity 오름차순 상위 8개. 원본 finalize 코드의 후보 10개 선택은 정렬 전 `head(10)`이므로 활성 점수 상위 정렬했다고 주장하지 않는다.
- 원본 전체 필드 사본: `references/evidence/final_reinvent_candidates.csv`. candidate_id→source_row→canonical_smiles→필터→예측→SDF/log를 연결한다.

| 최종 ID | affinity (kcal/mol) | CNN pose | predicted logS |
|---|---:|---:|---:|
| REINVENT_006 | −6.34 | 0.7726 | −2.25954 |
| REINVENT_066 | −6.14 | 0.8929 | −1.39228 |
| REINVENT_061 | −6.11 | 0.6868 | −3.25449 |
| REINVENT_089 | −6.10 | 0.7492 | −3.32108 |
| REINVENT_073 | −5.52 | 0.9513 | −2.80493 |
| REINVENT_019 | −5.25 | 0.8214 | −2.24874 |
| REINVENT_008 | −5.01 | 0.6780 | −2.32792 |
| REINVENT_059 | −4.66 | 0.6984 | −2.72580 |

`final_reinvent_candidates.sdf`는 SMILES로 다시 만든 최종 8개 구조 목록이며 원래 docked 3D pose 파일이 아니다. pose는 `reinvent_docking/outputs/{source_row}.sdf`에서 확인한다.
생성됐다는 이유로 신규성·특허 회피·ChEMBL 부재·주 후보보다 우수함이 증명된 것은 아니다.

## 8. 5주차 — 보고서, 그림, 새 세션 재생

- 존재 산출물: `report/final_screening_report.docx/.pdf`, `report/week5_solar_pro4_screening_report.docx/.pdf`.
- 생성 코드: 루트 `make_final_report.py`, `make_final_report_v2.py`, `make_week5_report.js`; `tools/`에도 일부 사본이 있다.
- 이 코드의 고정 문장·하드코딩 표는 검산 근거가 아니다. v2 파일의 주석만으로 SKILL.md가 실제로 실행됐다고 단정하지 않는다.
- 기존 보고서·`make_week5_report.js`의 Ro5 반전, 442/450·121/159 혼용, 이미 있는 redocking을 미완료라고 한 문장을 재생성 시 바로잡는다.
- `tools/make_week5_report.js`는 `__dirname`을 루트로 써서 tools 아래 CSV/report를 찾는다. 도구 사본을 그대로 실행 가능한 루트 스크립트로 오인하지 않는다.
- `experiment/fig1_screening_funnel.png`~`fig8_rmsd_validation.png`: 깔때기, affinity 분포, affinity-vs-CNN, 상위 10, ADMET, 용해도, REINVENT, RMSD. 그림 존재만으로 수치가 맞다고 보지 말고 원자료로 재검산한다.
- 최대 20쪽, 한국어, 핵심 결론 우선, 한 문단 한 메시지, 첫 용어 정의, matplotlib 그림 8개 이내. 최종 후보 ID·구조는 표/그림으로 제시한다.
- 본문: 초록 / 질병·표적·구조 / 주차별 방법 / 범위별 후보 수 / 모델 입출력·선정 이유·지표 / 재도킹 / 주 도킹·실패 / REINVENT / 한계·재현성·다음 단계 / 출처.
- 부록 또는 별도 CSV: 전체 159개 도킹 ID·상태·두 점수·SDF·로그, 최종 8개 생성 후보의 SMILES·판정 근거.
- 주 후보 활성·ADMET 연결표는 `experiment/activity_main_bace/main_candidates_integrated.csv`를 우선한다. 원본 `activity.csv` 15행을 현재 전체 커버리지로 쓰지 않는다. 새 활성 순위를 반영한 보고서 재생성은 별도 수행한다.
- Solar 연결·더미 JSON PASS·파일 생성·새 폴더 clone+새 Solar 세션 재생은 각각 다른 완료 조건이다. 마지막 두 작업의 실제 실행 증거 없이 ‘재현 완료’라고 쓰지 않는다.

재생 요청문:

> skill/screening-report/SKILL.md와 references/project-record.md를 읽고 검산 스크립트를 실행해. 견본과 본 과제의 입력 집합을 구분하고 실제 CSV·SDF·로그에서만 표를 작성해. 누락·불일치가 있으면 해당 결과 확정을 중단하고 파일과 이유를 알려 줘. 검산을 통과한 근거로 질병·표적, 모델 입출력, 후보 수, 최종 구조와 한계를 포함한 최대 20쪽 한국어 보고서를 report/ 아래 DOCX/PDF로 재생성해.

## 9. 중단 조건과 완료 판정

- 필요한 입력 누락, 예상치 못한 ID 중복, CSV 사본 간 불일치, flag/threshold 불일치, 성공 행의 SDF·로그 누락 또는 점수 불일치면 그 결과 확정을 중단한다.
- 활성 데이터의 정상 키는 `(candidate_id, model)`이며 같은 후보가 다른 모델에 나타나는 것은 중복 오류가 아니다.
- SMILES-only 데모 ADMET와 ChEMBL 후보는 검증된 구조 매핑 없이 행 순서로 결합하지 않는다.
- 원본 외부 폴더가 없으면 보존 집계로 설명할 수 있는 범위와 후보별 재계산 불가 범위를 명시한다. 누락을 추정값으로 채우지 않는다.
- 예측·도킹은 초기 계산 기반 후속 검증 우선순위다. 효능·선택성·임상 안전성 확정 문장을 쓰지 않는다.
- 인증값은 `/connect`에서만 관리한다. 키·토큰을 스킬·로그·Git·보고서에 넣지 않는다.
- 새 clone에서 같은 입력 ID·단계별 수·후보별 표·출처가 재현됐을 때 재생 완료다. 문장까지 같을 필요는 없다.

## 10. 파일 지도

```text
opencode.json                           # skills.paths로 ./skill 등록
skill/screening-report/SKILL.md          # 이 수행 기록·계산·보고 규칙
skill/screening-report/references/       # 상세 근거 지도·보존 집계/최종 후보
skill/screening-report/scripts/          # 읽기 전용 검산
experiment/target/                      # 표적 근거
experiment/structure_validation/        # 구조·재도킹
experiment/screening/                   # 견본 용해도와 3분자 ADMET 데모
experiment/docking/                     # 주 도킹 인덱스·실패
docking_main_bace/outputs/              # 주 도킹 원래 SDF·로그
docking_work_bace/                       # 소규모·병렬 시험
reinvent_docking/outputs/               # 생성 후보 도킹 SDF·로그
tools/                                  # 기존 계산·그림·보고 코드
docs/                                   # 과거 계획·인계·출처
report/                                 # DOCX/PDF 산출물
```

OpenCode를 프로젝트 루트에서 완전히 종료 후 재시작하고 `/skills`에서 `screening-report`와 설명을 확인한다. 원본은 이 파일 하나이며 `skills.paths`로 직접 읽으므로 별도 등록본 동기화는 필요 없다.
