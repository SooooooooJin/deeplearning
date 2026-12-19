# 과제 상세 근거 지도와 인계 기록

확인일: 2026-12-19. 이 파일은 `../SKILL.md`의 부속 기록이다.
저장소 루트의 상대 경로를 기본으로 사용한다. 아래 `SOURCE`는 원래 계산 작업 폴더 `C:/Users/DS/Desktop/딥러닝`이다.

## 1. 이번 스킬에 보존한 실제 원본 기록

`skill/screening-report/references/evidence/`의 파일은 다음 원본을 읽어 보존했다.
CSV는 BOM·줄바꿈이 달라도 파싱된 필드와 행 값으로 동일성을 검사한다.

| 보존 파일 | 원본 경로 | 범위 |
|---|---|---|
| `full_library_counts.csv` | SOURCE/counts.csv | 전체 라이브러리 구조 정리·Ro5 집계 |
| `candidate_counts.csv` | SOURCE/candidate_counts.csv | 본 과제 고정 512 표본→450 후보 |
| `activity.csv` | SOURCE/activity.csv | 3개 후보에 대한 5개 모델 예측 15행 전체 |
| `activity_model_metrics.csv` | SOURCE/experiment/activity_model_metrics.csv | BACE 대체 모델 5종 held-out 성능 |
| `solubility_model_metrics.csv` | SOURCE/experiment/solubility_model_metrics.csv | ESOL 평가와 본 과제 450→159 |
| `split_leakage_audit.csv` | SOURCE/split_leakage_audit.csv | BACE/ESOL scaffold split 집합 겹침 검사 |
| `parallel_docking_audit.json` | SOURCE/parallel_docking_audit.json | 12개 병렬 작업 집계 |
| `reinvent_screen_counts.json` | SOURCE/reinvent_screen_counts.json | 94행 이후 생성 후보 필터 집계 |
| `final_reinvent_candidates.csv` | SOURCE/final_reinvent_candidates.csv | 최종 8개 ID·SMILES·필터·예측·점수·출처 전체 |

보존 파일의 `reinvent_screen_counts.json`에서 invalid=0은 CSV에 들어온 94개에 대한 값이다.
샘플링 로그가 앞에서 제외한 6개를 포함한 ‘전체 invalid 0’이라는 뜻이 아니다.
`generated_total=94`도 CSV 행 수이지 요청한 100개와 동일한 분모가 아니다.

## 2. 실행 단계와 입출력

| 작업 | 입력 | 실행 코드 | 출력/기록 |
|---|---|---|---|
| 견본 Ro5 재현 | 배포 ZIP/chembl_37_id_smiles.txt | `tools/activity_input_screen.py` | 실행 cwd의 experiment/audit.csv, counts.csv, structures.png, check.html |
| 견본 ESOL | Delaney CSV, 견본 audit 대표행 | `tools/activity_input_predict.py` | `experiment/screening/activity_input_experiment_solubility.csv`에 보존된 442개 예측 |
| 전체 Ro5 | SOURCE/chembl_37_id_smiles/chembl_37_id_smiles.txt | SOURCE/experiment/run_ro5_screen.py | SOURCE/audit.csv, counts.csv |
| 전체 골격 빈도 예비 실습 | 전체 audit Ro5 통과행 | SOURCE/experiment/select_murcko_scaffolds.py | 전체 골격 빈도와 상위 3개; 본 과제 450 선택과 별도 |
| 본 과제 450 선택 | 동일 배포 데이터의 512 표본 | SOURCE/experiment/build_project_candidates.py | SOURCE/candidate_selection.csv, candidate_counts.csv |
| 본 과제 용해도 | candidate_selection.csv, ESOL | SOURCE/experiment/run_solubility_candidates.py | SOURCE/solubility.csv, experiment/solubility_model_metrics.csv |
| BACE 대체 활성 | MoleculeNet BACE, 당시 소규모 scaffold 후보 | SOURCE/experiment/run_bace_activity_fallback.py | SOURCE/activity.csv, experiment/activity_model_metrics.csv |
| ADMET 데모 | `smiles.csv` 3분자 | `tools/run_admet_ai.py` | `experiment/screening/admet_predictions.csv` 사본 |
| 본 과제 ADMET | SOURCE 후보 데이터 | SOURCE/experiment/run_admet_candidates.py, screen_admet_and_make_sdf.py | SOURCE/admet.csv, admet_screen_audit.csv, final_candidates.csv, docking_inputs/ |
| 12개 병렬 시험 | SOURCE/final_candidates.csv 앞 12개 | `tools/run_parallel_docking_test.py` | SOURCE/parallel_docking_results.csv, parallel_failures.csv, parallel_docking_audit.json; `docking_work_bace/parallel_outputs/` |
| 159개 주 도킹 | SOURCE/solubility.csv에서 True | `tools/run_main_docking_159.py` | `docking_main_bace/ligands/`, outputs/; SOURCE/main_docking_results.csv |
| 주 도킹 정리 | `docking_main_bace/outputs/` | `tools/finalize_main_docking.py` | 루트 main_docking_results.csv, failures.csv, main_docking_outputs/; experiment/docking/에 인덱스 사본 |
| REINVENT sampling | PubChem prior | `reinvent_sampling_100.toml`, SOURCE/reinvent_sampling_100.log | SOURCE/reinvent_generated_100.csv |
| 생성 후보 필터 | generated CSV, ESOL, BACE | `tools/run_reinvent_screen.py` | SOURCE/reinvent_screen_predictions.csv, reinvent_screen_audit.csv, reinvent_docking_candidates.csv |
| 생성 후보 도킹 | 교집합 10개 | `tools/run_reinvent_docking.py` | `reinvent_docking/ligands/`, outputs/; SOURCE/reinvent_docking_results.csv |
| 생성 최종 8개 | 생성 필터 audit와 도킹 결과 | `tools/finalize_reinvent_candidates.py` | 최종 CSV, 루트 final_reinvent_candidates.sdf, SOURCE/final_reinvent_trace_example.json |
| 보고서·그림 | 실제 결과 CSV | 루트 make_final_report*.py, make_week5_report.js, make_report_figures.py 및 tools/make_reinvent_figures.py | `report/`, `experiment/fig*.png` |

위 표는 실제 코드 위치/입출력을 설명한다. `tools/`의 일부 코드는 SOURCE 절대경로를 사용하고 기존 outputs를 비운다.
재계산할 때는 기존 결과를 보존한 별도 작업 디렉터리와 수정한 경로를 사용하고, 명령·버전·입력·seed를 새 실행 기록으로 남긴다.

## 3. 핵심 ID 역추적 예

### 주 도킹

- ID: `CHEMBL1186358`.
- 인덱스: `experiment/docking/main_docking_results.csv`, worker 1.
- 로그: `docking_main_bace/outputs/worker1_CHEMBL1186358.log`.
- pose: 같은 디렉터리의 `worker1_CHEMBL1186358.sdf`.
- mode 1: affinity −9.24 kcal/mol, CNN pose 0.6991. 로그의 CNN affinity 7.817과 혼동하지 않는다.
- 도킹 전 용해도 값은 SOURCE/solubility.csv의 동일 ID에서 찾아야 한다. 견본 CSV의 값으로 대체하지 않는다.
- 과거 활동 예측 15행에는 이 ID가 없었다. 2026-12-19 보완 후에는 `experiment/activity_main_bace/main_candidates_integrated.csv`에서 RF pIC50 5.922343, 활성 순위 34를 확인한다.

### 생성 최종 후보

- `REINVENT_006` → source_row 6 → `CC(C)(C)C(CCO)NC(=O)C(N)C1CCOCC1`.
- Ro5 위반 0, ADMET 통과, predicted logS −2.259541563620164, 용해도 통과.
- Morgan RF BACE fallback predicted pIC50 6.046103388514288.
- `reinvent_docking/outputs/6.log`와 `6.sdf`: affinity −6.34, CNN pose 0.7726.
- 최종 판정은 필터 통과 후 mode-1 affinity 상위 8개. 이 한 ID의 모든 필드는 보존 CSV에서 찾을 수 있다.

## 4. 기존 문서에서 발견한 불일치와 올바른 읽기

| 기존 문장/혼동 | 실제 근거에 따른 처리 |
|---|---|
| 453 Ro5 violations, 59 passes | candidate_counts의 pass_le_1=453, excluded_gt_1=59로 수정 |
| 442개에 대해 분석한 것이 본 과제 전체 | 견본 대표 442 / 본 과제 선택 450 / 골격 그룹 442로 나눔 |
| 121개가 주 도킹 159개로 이어짐 | 견본과 본 과제의 별도 입력·재학습 결과임을 명시 |
| ChEMBL 2,921,148개에서 시작 | 이 배포 파일은 2,897,819행; 웹 집계와 혼용 금지 |
| 모든 후보에 ChemBERTa/Chemprop 활성 예측 | 과거 활성 CSV는 3 ID×5 대체 모델. 12-19 새 실행은 주 도킹 159 ID×5 대체 모델(795행); Chemprop 모델 실행 근거 없음 |
| 로컬 admet_predictions.csv가 전체 후보 예측 | CCO·benzene·aspirin 3개 데모 |
| native redocking이 아직 없음 | 구조 선택 보고서에 BACE mode 1 0.22 Å, EGFR mode 3 1.24 Å 있음 |
| EGFR 재도킹 최상위 성공 | mode 1 RMSD 8.35 Å이므로 실패, ensemble 내 성공만 인정 |
| 컨테이너 GPU 미지원이라 모든 도킹 CNN 없음 | 2주차/소규모 시험은 CNN off; 후속 주 도킹·REINVENT 로그에는 CNN rescore 존재 |
| GNINA mode 1은 항상 affinity 최저 | CNN rescore 출력 모드와 affinity 재정렬을 구분 |
| REINVENT가 100개 신규 화합물 확보 | 요청 100, CSV 94, canonical 고유 87, 도킹 10, 최종 8; 신규성 별도 검증 |
| REINVENT prior 검증 완료 | 로그의 invalid hash 이력을 보존하고 완료로 쓰지 않음 |
| Solar 이름으로 저장된 PDF라 Solar 재생 검증 완료 | 파일명·metadata는 실제 모델 호출/새 세션 재생 증거가 아님 |

## 5. 저장소 자체로 가능한 검산과 외부 의존성

로컬 검산 가능: 보존 집계 산술, 활성 15행과 5개 평가 지표, 견본 442/121,
ADMET 데모 3행, 주 도킹 159행과 실제 SDF·로그, 최종 REINVENT 8개와 실제 도킹 점수.

다음은 SOURCE에 있으며 저장소에 전체 원자료가 복사된 것은 아니다:

- 배포 ZIP/전체 TSV와 대용량 전체 audit.
- candidate_selection.csv 450행, 본 과제 solubility.csv 450행.
- 본 과제 admet.csv, admet_screen_audit.csv와 소규모 final_candidates.csv.
- BACE/ESOL 학습 CSV와 본 과제 후보 구성·학습 스크립트 일부.
- REINVENT 생성 94행, 전체 87개 필터 audit/예측, 도킹 후보/결과 10행, sampling 로그 및 prior.
- 병렬 시험 인덱스·실패 파일과 직렬 비교의 추가 실행 기록.

`--source-root`는 현재 PC에 남아 있는 원본을 함께 검사한다. 이 검사를 통과해도 새 clone+Solar 재생 완료가 되지는 않는다.
새 PC에서 후보별 재계산·전체 재생을 요구하면 위 원자료·코드·모델의 확보 및 상대경로 정리가 선행되어야 한다.

## 6. 과제 완료 상태를 표현하는 법

| 항목 | 근거에 맞는 상태 |
|---|---|
| 표적 근거·두 구조 선정 | 문서와 구조 파일 존재 |
| 2주차 재도킹 | 결과·RMSD 기록 존재; EGFR 최상위 실패 구분 |
| 견본 및 본 과제 후보/용해도 | 별도 실행 결과 존재 |
| 활성 모델 | GNN checkpoint 대신 5개 대체 모델; 12-19에 주 도킹 159개 전원 예측·독립 검산 완료 |
| ADMET | 데모와 본 과제 원본을 구분해 보존 |
| 병렬 시험 | 12개 작업 수·중복 검사 존재; 직렬 대비 성능 입증은 별도 |
| 주 도킹 | 159개 실제 SDF/로그와 인덱스 |
| REINVENT | 생성·필터·도킹·8개 최종 목록; prior 검증 오류 이력 존재 |
| 보고서 | DOCX/PDF 존재; 이 스킬에 맞춘 새 생성·검수는 별도 실행 |
| OpenCode 발견 | opencode 1.19.5의 `opencode debug skill`에서 screening-report의 이름·한국어 설명·파일 위치·본문 로드 확인; 현재 UI 세션은 재시작 필요 |
| 새 clone·새 Solar 재생/짝 교환 검산 | 완료 로그가 확인되지 않아 미검증으로 기록 |

## 7. 스킬 보완 후 실제 검증 기록 (2026-12-19)

실행 명령:

```powershell
python skill/screening-report/scripts/verify_evidence.py --source-root "C:/Users/DS/Desktop/딥러닝"
opencode --version
opencode debug skill
git diff --check
```

- 검산 결과 `status: PASS`, 종료 코드 0.
- 보존한 CSV 7개와 JSON 2개는 원본과 파싱 값 일치.
- 견본 442행 / 용해도 통과 121, 본 과제 450행 / 용해도 통과 ID 159개와 주 도킹 ID 집합 일치.
- 주 도킹 159개 성공 / 실패 0, worker 80·79, 중복 ID 0. 각 행의 SDF 존재와 로그 mode-1 affinity·CNN pose 일치.
- 활성 예측 15행(3 ID×5 모델), ADMET 데모 3행 확인.
- 생성 CSV 94행, 도킹 성공 10개; 최종 8개가 affinity 상위 8개와 일치. 최종 8개 구조 목록의 ID와 실제 도킹 로그도 확인.
- `opencode --version`: 1.19.5. `opencode debug skill`: `screening-report`의 이름·설명·실제 SKILL.md 경로와 본문이 출력됨.
- `git diff --check`: 종료 코드 0. Git의 LF→CRLF 안내 외 공백 오류 없음.
- 위 검증은 기존 산출물의 일관성 검사이며 모델 재학습·도킹 재실행·Solar 새 세션 보고서 생성은 아니다.

## 8. 주 도킹 159개 BACE 활성 보완 (2026-12-19)

사용자 요청으로 `tools/run_main_bace_activity.py`를 새로 작성해 기존 대체 모델 5종을 실제 재학습·평가하고 주 도킹 159개 전원을 예측했다. 과거 원본 `activity.csv`와 평가 CSV는 보존했다.

| 근거 경로 (`experiment/activity_main_bace/` 기준) | 내용 |
|---|---|
| `inputs/bace_training_source.csv` | 원본 BACE의 mol/CID/pIC50 1,513행 |
| `inputs/candidates.csv`, `admet.csv`, `docking.csv` | 검증된 주 도킹 159개 입력 스냅샷 |
| `training_split.csv` | canonical 구조 중복 검사 후 train/test 1,266/247, 골격 overlap 0 |
| `model_metrics.csv`, `heldout_predictions.csv` | 모델 5종 평가 및 test 247개×5종의 실측/예측 값 |
| `activity_predictions.csv` | 159개×5종=795행; 정상 키 `(candidate_id, model)` |
| `candidate_domain.csv` | 후보-학습 exact 구조 overlap 0, 학습에 있는 골격 5, 최근접 Tanimoto |
| `main_candidates_integrated.csv` | 주 RF 활성 내림차순으로 정렬한 159개 활성·ADMET·용해도·도킹 연결표 |
| `top20_by_activity.csv` | 활성 단독 상위 20개; 최종 선정 목록은 아님 |
| `run_manifest.json` | 실제 명령, 버전, 완료 시각, 입력/출력 SHA-256, 방법과 한계 |
| `models/` | 로컬 fit 모델과 embedding 캐시; Git 제외, 보존 입력으로 재생성 |

방법 보완: TF-IDF vocabulary는 train에만 fit한 pipeline으로 holdout을 평가했다. 따라서 이전 TF-IDF MAE 0.89616 대신 새 실행은 0.894585이며 두 평가를 혼용하지 않는다. 다른 네 모델의 지표는 기존 기록과 일치하는 수준이다. ChemBERTa revision은 CCO 실습과 같은 revision으로 고정했지만 pooling은 기존 활성 코드처럼 특수 토큰을 포함한다.

주 모델은 이전 평가 근거에 따라 RF로 사전 고정했다. 활성 1위 CHEMBL4762239(pIC50 6.734643, 약 184.23 nM)는 기존 ADMET 필터에 탈락한다. 도킹 1위 CHEMBL1186358(pIC50 5.922343, 약 1,195.80 nM)는 활성 34위다. 후보 예측과 실측, 활성 순위와 도킹 순위, 상위 목록과 최종 후보 선정을 구분한다.

실행·검증:

```powershell
python tools/run_main_bace_activity.py --source-root "C:/Users/DS/Desktop/딥러닝"
python tools/run_main_bace_activity.py
python skill/screening-report/scripts/verify_main_activity.py --check-models
python skill/screening-report/scripts/verify_evidence.py --source-root "C:/Users/DS/Desktop/딥러닝"
```

첫 실행에서 입력을 보존했고, 독립 검산 중 float32 예측의 IC50 환산 정밀도 차이를 발견해 float64로 통일한 뒤 두 번째 명령으로 다시 계산했다. 최종 검산은 795개 예측의 단위 환산·ID 집합·원본 연결·holdout MAE/R² 재계산과 로컬 모델 5종의 재로드 예측 일치를 확인한다. 최종 실행 계산시간은 약 23초(CPU)이며 전체 작업 시간이나 도킹 속도로 해석하지 않는다. 이 보완은 모델 계산과 근거 갱신이며 기존 DOCX/PDF 재생성은 포함하지 않았다.
