# 주 도킹 159개 BACE 활성 예측 보완

실행일: 2026-12-19. 주 도킹 159개 모두에 대해 5개 대체 회귀 모델로 예측했다(795행).

## 먼저 볼 파일

- **`main_candidates_integrated.csv`**: 후보별 SMILES, 모델별 pIC50, 주 RF 예측과 환산 IC50(nM), 용해도, ADMET, 도킹 점수, pose/log 경로를 한 행에 연결한 159행 표.
- `activity_predictions.csv`: 후보×모델별 상세 예측 795행.
- `top20_by_activity.csv`: RF 활성 예측 순위 상위 20개. 최종 약물 후보 선정 목록이 아니다.
- `model_metrics.csv`: 이번 실행에서 새로 계산한 모델 5종의 holdout 성능.
- `candidate_domain.csv`: 학습 구조와의 일치 여부 및 최근접 구조 유사도.
- `training_split.csv`, `heldout_predictions.csv`: 평가 split과 실제 평가 예측값.
- `inputs/`: 실제 사용한 학습 원자료 및 후보 159개 입력 스냅샷.
- `run_manifest.json`: 명령, 버전, 고정 모델 revision, 입출력 해시와 한계.

## 방법과 성능

MoleculeNet BACE 1,513개를 canonical 구조 중복 검사(중복 0)한 뒤 Murcko scaffold 기준으로 train 1,266/test 247로 분할했다. train/test 골격 겹침은 0이다. 각 모델을 평가한 다음 전체 BACE 데이터로 새로 학습해 후보를 예측했다.

| 모델 | test MAE (pIC50) | test R² |
|---|---:|---:|
| Morgan RF (주 모델) | 0.591177 | 0.676559 |
| Morgan ExtraTrees | 0.684784 | 0.493402 |
| 6-descriptor MLP | 0.836655 | 0.352876 |
| SMILES TF-IDF + Ridge | 0.894585 | 0.326614 |
| ChemBERTa embedding + Ridge | 0.872552 | 0.374510 |

RF는 과거 평가 근거에 따라 이번 실행 전에 주 모델로 정했다. TF-IDF vocabulary는 평가 학습셋에만 fit한다. ChemBERTa는 `DeepChem/ChemBERTa-77M-MLM` revision `ed8a5374f2024ec8da53760af91a33fb8f6a15ff`를 동결해 attention-mask mean embedding(특수 토큰 포함)을 사용했다. 수업 사전학습 GNN checkpoint 실행 결과와는 구분한다.

예측 pIC50는 높을수록 높은 활성 방향이며 `IC50(nM) = 10^(9 − pIC50)`로 환산한다. 두 값은 동일 예측의 단위 표현이며 실측 효능이 아니다. 후보와 학습 데이터의 canonical 구조 일치는 0/159, 학습 데이터에 존재하는 골격은 5/159이다. 구조 유사도는 보조 정보이며 보정된 불확실성이 아니다.

## 결과를 읽을 때

- RF 활성 단독 1위: **CHEMBL4762239**, pIC50 **6.734643**, 약 **184.23 nM**. 도킹 affinity −8.38 kcal/mol, CNN pose 0.5663. 기존 ADMET 필터에는 탈락하므로 이 결과만으로 최종 후보로 선정하지 않는다.
- 도킹 affinity 1위: **CHEMBL1186358**, RF pIC50 **5.922343**, 약 **1,195.80 nM**, 활성 순위 **34**. 도킹과 활성 예측의 순위는 다르다.
- 159개 중 기존 프로젝트 ADMET 기준 통과는 **14개**다. BBB는 표에 별도 예측값으로 제공하며 해당 프로젝트 필터에는 포함되지 않는다.
- 활성 임계값을 새로 도입하거나 도킹 점수와 활성 값을 합산하지 않았다.

## 검산과 재실행

저장된 CSV 검산(표준 라이브러리만 사용):

```powershell
python skill/screening-report/scripts/verify_main_activity.py
python skill/screening-report/scripts/verify_evidence.py
```

로컬 모델을 다시 불러와 795개 예측값까지 확인:

```powershell
python skill/screening-report/scripts/verify_main_activity.py --check-models
```

보존한 입력으로 새 출력 폴더에 재계산:

```powershell
python tools/run_main_bace_activity.py --output "experiment/activity_main_bace_replay"
```

패키지 버전은 `run_manifest.json`에 있다. 고정 revision의 Hugging Face 모델이 로컬 캐시에 있어야 한다. 로컬 모델과 embedding 파일(`models/*.joblib`, `*.npz`)은 재생성 가능하므로 Git에서 제외한다. 새 PC에서는 위 재계산 후 `--directory "experiment/activity_main_bace_replay" --check-models`로 확인한다.

원래 3개 후보용 `activity.csv`와 기존 도킹 결과는 보존했다. 기존 DOCX/PDF의 문장과 표는 이번 계산으로 자동 갱신되지 않으므로 다음 보고서 생성 시 이 폴더의 결과를 사용해야 한다.
