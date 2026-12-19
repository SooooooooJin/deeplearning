# BACE1 가상 스크리닝 계산 파이프라인: ChEMBL 후보 선별과 REINVENT 생성 후보 비교

**AI신약학과 전수진**

## 초록

BACE1을 주 표적으로 ChEMBL 37 후보 512개 고정 해 표본을 구조 규칙·용해도 예측·BACE1 활성 예측·분자 도킹·ADMET로 좁혀 최종 검토 후보 10개를 골랐고, REINVENT 4 생성 후보 8개와 비교했다. 주 표적 구조는 BACE1 4FM7(1.56 Å)이고 EGFR 1M17(2.60 Å)은 재도킹 점검만 했다. 활성 예측은 MoleculeNet BACE로 학습한 대체 회귀 모델 5종을 썼고 주 모델은 RF다. 본 도킹 159개의 affinity 중앙값은 -6.72 kcal/mol, CNN pose score 중앙값은 0.618이며, 사후 ADMET 통과 14개에서 비지배 검토로 10개를 남겼다. 생성 후보 8개의 affinity 범위는 -6.34 ~ -4.66 kcal/mol로 ChEMBL 159개 중앙값 -6.72보다 높다.

## 1. 서론

BACE1(β-site amyloid precursor protein cleaving enzyme 1)은 amyloid-β(Aβ) 생성 경로의 첫 단계인 APP 절단을 수행하는 β-secretase다. BACE1 억제는 Aβ 생성을 낮추려는 표적이며, 알츠하이머병 치료 기전으로 연구돼 왔다. 다만 BACE1 억제제는 Aβ 지표를 낮추더라도 효과 부족 또는 안전성 문제로 임상시험이 중단된 사례가 보고돼 있어, 이번 계산 결과는 초기 후보 탐색으로만 해석한다. EGFR은 활성화 변이가 있는 일부 비소세포폐암(NSCLC)에서 tyrosine kinase inhibitor가 표적 치료로 쓰이는 근거가 있어 억제 표적으로 검토했다. EGFR 백업 구조 1M17은 인간 wild-type kinase domain의 erlotinib 공결정 구조이므로, 이 재도킹은 야생형 결합 자세 재현을 확인하는 용도로만 쓰고 변이 특이적 효능을 주장하지 않는다. 두 표적의 조절 방향은 모두 억제다. 이 연구는 ChEMBL 37 후보에서 구조에 기반한 여러 필터를 거쳐 BACE1 계산 스크리닝 후보를 좁히고, REINVENT로 기존 목록 밖의 화학 공간을 넓힌 생성 후보와 비교하는 것을 확인한다.

## 2. 연구 방법

### 2.1 파이프라인 개요

파이프라인은 구조 필터(Ro5) → 구조 다양성(Bemis-Murcko 골격) → 용해도 예측(ESOL MLP) → 활성 예측(회귀 5종) → 분자 도킹(GNINA) → 사후 ADMET(ADMET-AI) → 비지배 검토(파레토)의 순서다. 각 단계 통과분만 다음 단계로 보낸다. 전체 라이브러리 집계는 별도 실행으로, 표본 기반 본 과제와 구분한다.

### 2.2 표적과 구조

BACE1 주 표적 구조는 4FM7(사람, 변이 없음, 1.56 Å, 공결정 리간드 0UP)이고 EGFR 백업 구조는 1M17(사람, wild type, 2.60 Å, 공결정 리간드 AQ4/erlotinib)이다. 앞서 검토한 BACE1 구조 4FCO, 3UQU, 3TPP, 2NTR은 RCSB 항목에 변이가 적혀 있어 제외했다. 리간드는 SMILES에서 RDKit으로 수소 추가 후 EmbedMolecule(seed 13, useRandomCoords), UFF 최대 100회로 만들었다. 수용체는 chain-A ATOM 기록에서 공결정 리간드와 물을 뺀 PDB 파일로 준비했다. 재도킹은 seed 20261127, exhaustiveness 8, 출력 모드 9개, native ligand 기준 autobox, CNN scoring 끔으로 돌렸고, RMSD는 대칭 등가 원자를 맞춘 뒤 중원자 기준으로 계산했다.

### 2.3 모델 선정과 계산 자원 제약

| 단계 | 쓴 모델·도구 | 고른 이유 | 제약이 바꾼 것 |
|---|---|---|---|
| 구조 필터 | RDKit 기술자 기반 Ro5 | 규칙 기반이라 수백만 건에도 비용이 들지 않는다 | 전체 2,897,819개를 모두 뒤의 단계로 보낼 수 없어, 해시로 고정한 512개 표본에 같은 규칙을 적용했다 |
| 구조 다양성 | Bemis-Murcko 골격 | 비슷한 구조가 몰리는 것을 막는다 | 골격 그룹당 최대 3개로 450개를 남겨 뒤 단계의 계산량을 맞췄다 |
| 용해도 | Delaney/ESOL 기술자 6개 + MLP | 입력이 가볍고 holdout으로 오차를 잴 수 있다 | 기술자 기반이라 CPU로 충분하다 |
| 활성 | Morgan 지문 + RF, ExtraTrees, 기술자 MLP, 문자 TF-IDF + Ridge, ChemBERTa + Ridge | 표현 방식이 다른 다섯 가지를 같은 분할로 비교해 한 표현에 기대지 않는다 | 수업의 사전학습 GNN checkpoint를 확보하지 못했고 deepchem도 설치되지 않아 대체 회귀 모델을 썼다. ChemBERTa는 CPU라 encoder를 얼리고 embedding에 Ridge만 얹었다 |
| ADMET | ADMET-AI 사전학습 모델 | 추가 학습 없이 여러 endpoint를 한 번에 낸다 | 직접 학습하지 않고 사전학습 가중치를 그대로 썼다 |
| 도킹 | GNINA v1.3.3, CNN fast rescore | 물리 기반 점수와 학습 기반 자세 점수를 함께 얻는다 | 컨테이너에서 GPU가 인식되지 않아 2주차 재도킹은 CNN을 껐다. exhaustiveness 8, 출력 모드 3개로 묶고 worker 둘로 나눠 159개를 돌렸다 |
| 구조 생성 | REINVENT 4, PubChem prior | 기존 목록 밖의 화학 공간을 넓힌다 | CPU 샘플링이라 100개만 뽑았다 |

여섯 종류의 학습·사전학습 모델과 한 종류의 생성 모델을 썼다. 같은 후보 집합에 서로 다른 표현을 적용한 것이 활성 모델 5종이다. Ro5 기준은 분자량 500 이하, logP 5 이하, 수소결합공여체 5 이하, 수소결합수용체 10 이하이며 위반을 각각 1로 더한다. 위반 1개 이하만 통과로 세고 위반 2개 이상을 탈락으로 센다.

### 2.4 세 가지 계산 범위의 구분

| 범위 | 흐름 | 쓰이는 곳 |
|---|---|---|
| 수업 견본 재현 | 배포 2,897,819행 → 고정 표본 512 → 유효·고유 512 → Ro5 위반 ≤ 1 통과 453 → 골격당 대표 1개 442 → 예측 logS ≥ -4 통과 121 | 3.2의 견본 재현, 3.3의 용해도 분포 |
| 본 과제 후보·주 도킹 | 같은 표본 512 → Ro5 통과 453 / 탈락 59 → Murcko 골격 그룹 442 → 그룹당 최대 3개로 후보 450 → 용해도 통과 159 → 주 도킹 성공 159 → 사후 ADMET 통과 14 → 비지배 검토 10 | 3.2, 3.5, 3.6의 주 흐름 |
| 전체 라이브러리 정리 별도 실행 | 전체 2,897,819 → 유효 2,897,804 / invalid 15 → 고유 2,897,639 / 중복 제거 165 → Ro5 통과 2,501,910 / 탈락 395,729 | 3.2의 규모 설명 |

453은 Ro5 위반 1개 이하 통과 수이고 59가 위반 2개 이상 탈락 수다. 442는 골격 그룹 수다. 견본에서만 대표 분자 수와 같고 본 과제의 선택 분자 수는 450이다. 121과 159는 입력 집합과 재학습 방식이 다른 별도 실행 결과다. 배포 파일 행 수 2,897,819는 ChEMBL 웹사이트의 다른 시점 화합물 수와 같은 값이 아니다.

### 2.5 실행 환경

계산은 다른 PC에서 수행했고 보고서는 저장소를 clone한 PC에서 쓴다. 절대경로는 재현되지 않는다. Python 3.14.7, numpy 2.5.4, pandas 3.1.1, RDKit 2026.9.2, scikit-learn 1.9.1, PyTorch 2.15.0, transformers 5.22.1에서 실행했고 CPU 계산 시간은 약 22.86초다. GNINA v1.3.3 master:6fe1ce2(2026-06-30 빌드), Docker Desktop 4.90.0 / Engine 29.7.2, GPU는 RTX 4060(driver 610.88)이나 컨테이너 안에서는 인식되지 않아 CNN scoring을 껐다. ChemBERTa는 revision ed8a5374f2024ec8da53760af91a33fb8f6a15ff를 고정했고 encoder를 얼린 채 attention mask 평균을 썼으며 잘린 서열은 0개다. TF-IDF 어휘는 평가 때 train에만 맞췄다. REINVENT는 별도 환경(Python 3.11.18, torch 2.12.0+cpu, RDKit 2026.09.1)에서 CPU로 돌렸다. 이 보고서를 쓴 모델은 Solar Pro 4이며 추론 수준은 max로 설정했다.

## 3. 결과

### 3.1 표적과 구조

| 표적 | 구조 | 해상도 | 공결정 리간드 | mode 1 affinity | mode 1 RMSD | 최저 RMSD |
|---|---|---:|---|---:|---:|---|
| BACE1 | 4FM7, 사람, 변이 없음 | 1.56 Å | 0UP | -9.74 kcal/mol | 0.22 Å | mode 1, 0.22 Å |
| EGFR | 1M17, 사람, wild type | 2.60 Å | AQ4(erlotinib) | -7.16 kcal/mol | 8.35 Å | mode 3, 1.24 Å (affinity -6.93 kcal/mol) |

RMSD는 대칭 등가 원자를 맞춘 뒤 중원자 기준으로 계산했다. 흔히 쓰는 2 Å 기준으로 보면 두 구조 모두 9개 모드 안에 native 자세가 들어 있다. EGFR은 affinity 1위 자세가 통과한 것이 아니다. 앞서 검토한 BACE1 구조 4FCO, 3UQU, 3TPP, 2NTR은 RCSB 항목에 변이가 적혀 있어 제외했다.

### 3.2 후보 축소

전체 라이브러리 별도 실행 결과는 2,897,819행 중 유효 2,897,804개, invalid 15개, 고유 2,897,639개, 중복 제거 165개, Ro5 통과 2,501,910개, 탈락 395,729개다. 이 집계는 본 과제 표본과 별도 실행이다.

세 범위의 단계별 수는 표 5와 그림 1에 정리했다. 견본 재현은 512 → 453 → 442 → 121의 흐름이고 본 과제는 512 → 453 → 450 → 159 → 14 → 10의 흐름으로, 두 흐름을 한 줄로 잇지 않는다.

| 범위 | 512 | Ro5 통과 | Ro5 탈락 | 골격 그룹 / 대표 | 선택 후보 | 용해도 통과 | 도킹 | ADMET 통과 | 검토 후보 |
|---|---|---|---|---|---|---|---|---|---|
| 견본 재현 | 512 | 453 | — | 442 대표 | 442 | 121 | — | — | — |
| 본 과제 | 512 | 453 | 59 | 442 그룹 | 450 | 159 | 159 | 14 | 10 |
| 전체 라이브러리 | 2,897,819 | 2,501,910 | 395,729 | — | — | — | — | — | — |

견본 재현에서 골격 대표의 첫 세 ID는 CHEMBL496737, CHEMBL5289226, CHEMBL1989550이다. 본 과제의 골격 그룹 442개 전체 목록은 저장소 결과 파일에 대표 ID 세 개만 기록돼 있다.

![그림 1. 본 과제 단계별 후보 수 512 → 453 → 450 → 159 → 14 → 10](figures/fig1_funnel.png){width=14}

그림 1. 본 과제 단계별 후보 수 512 → 453 → 450 → 159 → 14 → 10

### 3.3 용해도 예측

ESOL 입력 특성은 분자량, logP, 수소결합공여체, 수소결합수용체, TPSA, 회전 가능 결합 수의 6개다. Delaney 데이터 1,128개를 Murcko 그룹 분할(test 비율 0.2, 난수 13)로 train 1,025 / test 103으로 나누었고 holdout MAE는 0.7004 logS 단위다. 통과 기준은 logS ≥ -4이며 경계값 부근은 모델 오차 범위 안이다.

견본은 train 분할로 학습한 모델로 대표 442개를 예측해 121개가 통과했다. 442행 전부의 예측 logS 범위는 -10.157 ~ -0.801, 평균 -4.643이다. 본 과제는 분할 평가 뒤 ESOL 전체로 다시 학습해 후보 450개를 예측했고 159개가 통과해 그대로 도킹 입력이 됐다.

견본 파일과 본 과제 집합의 관계는 다음과 같다. 도킹한 159개 중 견본 442개 파일에 있는 것은 154개, 없는 것은 5개(CHEMBL1456364, CHEMBL1526025, CHEMBL1992456, CHEMBL2030915, CHEMBL2270423)다. 도킹한 159개 중 견본 logS 통과 121개에 드는 것은 115개이고 견본 통과 집합 밖인 것은 44개다. 이 차이는 선정 규칙이 어긋난 것이 아니라 두 실행의 입력 집합과 학습 범위가 다르기 때문이다. 본 과제의 159개는 450개를 ESOL 전체 재학습 모델로 예측해 통과시킨 결과다.

### 3.4 활성 예측

수업의 사전학습 GNN checkpoint는 확보되지 않아 MoleculeNet BACE 데이터로 학습한 대체 회귀 모델 5종을 썼다. 원자료 1,513개를 canonical SMILES로 중복 검사한 결과 중복은 0건이었고, Murcko 골격 분할로 train 1,266 / test 247을 만들었으며 골격 겹침은 0이다. 각 모델은 holdout 평가 뒤 1,513개 전체로 다시 학습해 주 도킹 159개를 예측했다. 출력은 pIC50이며 클수록 높은 활성 방향이다. 예측 795행은 후보 ID와 모델 이름의 쌍이 정상 키다. 후보와 학습 집합의 구조 일치는 0건, 학습에 이미 있는 골격은 159개 중 5개다. `predicted_IC50_nM = 10^(9-pIC50)`은 같은 예측의 단위 변환이고 실측 IC50이 아니다.

| 모델 | 설정 | test MAE | test R² |
|---|---|---:|---:|
| Morgan_RF_baseline | Morgan radius 2, 2048 bit; RF 200 trees, min_samples_leaf 2, seed 13 | 0.5912 | 0.6766 |
| Morgan_ExtraTrees_baseline | 같은 지문; ExtraTrees 200 trees | 0.6848 | 0.4934 |
| Descriptors_MLP_baseline | 특성 6개; StandardScaler + MLP (64,32) | 0.8367 | 0.3529 |
| SMILES_TFIDF_Ridge_baseline | 문자 2~5그램, Ridge alpha 10 | 0.8946 | 0.3266 |
| ChemBERTa_Ridge_fallback | ChemBERTa-77M-MLM mean embedding + Ridge alpha 10 | 0.8726 | 0.3745 |

주 모델은 이전 holdout 평가를 근거로 실행 전에 RF로 고정했다. 활성 예측의 적용 범위는 넓지 않다. 후보와 학습 집합의 구조 일치 0건, 학습에 있는 골격 5건이며 최근접 Tanimoto는 참고값이고 예측 정확도의 보증이 아니다.

![그림 4. 활성 모델 5종의 MAE와 R²](figures/fig4_model_metrics.png){width=14}

그림 4. 활성 모델 5종의 MAE와 R²

### 3.5 도킹 결과

리간드는 SMILES에서 수소 추가, EmbedMolecule(seed 13, useRandomCoords), UFF 최대 100회로 만들었다. 실행 설정은 receptor 4FM7_receptor.pdb, native ligand 기준 autobox_add 4, seed 20261214, exhaustiveness 8, 출력 모드 3개, CNN fast rescore다. 대표값은 출력 mode 1이다. affinity는 결합 점수이며 값이 낮을수록 유리한 방향이고, CNN pose score는 자세 신뢰도 점수로 결합 세기가 아니다.

| 항목 | 값 |
|---|---|
| 행 수 / 고유 ID | 159 / 159 (중복 없음) |
| status success / returncode 0 | 159 / 159 |
| 실패 기록 | 0행 |
| worker 1 / worker 2 | 80 / 79 |
| affinity 범위 | -9.24 ~ -4.26 kcal/mol |
| affinity 평균 / 중앙값 / 표준편차 | -6.61 / -6.72 / 0.93 kcal/mol |
| affinity ≤ -8 / ≤ -7 | 11개 / 58개 |
| CNN pose score 범위 | 0.1509 ~ 0.9354 |
| CNN pose score 평균 / 중앙값 | 0.606 / 0.618 |
| CNN pose score ≥ 0.8 | 23개 |
| 두 점수의 상관(Pearson) | r = 0.268 |

affinity 상위 5개: CHEMBL1186358(-9.24, pose 0.6991), CHEMBL184522(-8.81, 0.4206), CHEMBL12325(-8.75, 0.4525), CHEMBL4762239(-8.38, 0.5663), CHEMBL2048467(-8.29, 0.5517).

CNN pose score 상위 5개: CHEMBL5594468(0.9354, affinity -6.88), CHEMBL4544438(0.9227, -5.72), CHEMBL1992456(0.9121, -5.11), CHEMBL3471843(0.8997, -7.57), CHEMBL1456364(0.8952, -5.98).

affinity는 낮을수록, pose score는 높을수록 유리한 방향이다. 부호가 반대이므로 r이 양수라는 것은 두 점수가 서로 다른 순위를 낸다는 뜻이다. 상위 5개 목록이 하나도 겹치지 않는 것도 같은 사실을 보여준다. 두 점수를 합산한 값은 만들지 않았고, 한쪽을 다른 쪽으로 환산한 값도 없다.

병렬 소규모 시험은 별도 실행이다. 소규모 후보 14개 중 12개를 worker 둘에 6개씩 배정해 seed 20261214, 출력 모드 3개, CNN 끔으로 돌렸고 12개 성공·0개 실패다. 직렬 실행과의 시간·메모리·동일성 비교 기록은 없다.

![그림 2. 본 도킹 159개의 affinity 분포](figures/fig2_affinity_hist.png){width=14}

그림 2. 본 도킹 159개의 affinity 분포

![그림 3. affinity와 CNN pose score의 관계](figures/fig3_affinity_vs_cnn.png){width=14}

그림 3. affinity와 CNN pose score의 관계

### 3.6 ADMET와 최종 검토 후보

ADMET-AI 사전학습 모델의 예측을 주 도킹 159개에 연결해 프로젝트 기준을 다시 적용했다. 기준은 AMES, Carcinogens_Lagunin, ClinTox, DILI, hERG가 모두 0.5 미만이고 HIA_Hou, Bioavailability_Ma, PAMPA_NCATS가 모두 0.5 이상이며 예측 logS가 -4 이상인 것이다. 통과는 14개다. BBB_Martins는 참고값으로만 남겼다.

선정 규칙은 실행 전에 정했다. 통과한 14개에서 RF pIC50 최대화, mode 1 affinity 최소화, CNN pose score 최대화의 비지배(파레토) 집합을 남긴다. 어떤 후보가 다른 후보보다 세 지표 모두 불리하지 않고 적어도 하나에서 더 좋으면 뒤의 것을 지배한다. 결과는 10개이며 표시 순서는 RF pIC50 내림차순, 동점은 ID 오름차순이다.

| 순서 | ChEMBL ID | RF pIC50 | 환산 IC50 (nM) | affinity (kcal/mol) | CNN pose | 예측 logS | 159개 중 활성 순위 |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | CHEMBL3094059 | 6.0924 | 808.39 | -4.88 | 0.8316 | -0.137 | 14 |
| 2 | CHEMBL3474286 | 6.0856 | 821.11 | -7.13 | 0.7346 | -2.365 | 16 |
| 3 | CHEMBL4534315 | 5.7070 | 1963.15 | -5.30 | 0.7742 | -1.305 | 54 |
| 4 | CHEMBL2270423 | 5.6687 | 2144.35 | -5.65 | 0.8861 | -3.291 | 59 |
| 5 | CHEMBL4544438 | 5.5506 | 2814.37 | -5.72 | 0.9227 | -1.518 | 81 |
| 6 | CHEMBL481856 | 5.4657 | 3422.01 | -6.15 | 0.7596 | -2.755 | 89 |
| 7 | CHEMBL3742157 | 5.2851 | 5186.31 | -7.27 | 0.5579 | -3.373 | 106 |
| 8 | CHEMBL1353032 | 4.4931 | 32127.09 | -7.17 | 0.6175 | -2.557 | 138 |
| 9 | CHEMBL4522660 | 3.7385 | 182617.46 | -6.16 | 0.8150 | -2.704 | 154 |
| 10 | CHEMBL1456364 | 3.5855 | 259716.97 | -5.98 | 0.8952 | -1.662 | 158 |

지배돼 빠진 4개는 CHEMBL3458356(5.6302, -6.62, 0.6180), CHEMBL3553649(5.4703, -6.51, 0.6894), CHEMBL109708(3.7445, -4.26, 0.8599), CHEMBL1376378(3.5857, -4.96, 0.7934)이다.

10개 전부가 강한 활성 후보라는 뜻은 아니다. 낮은 RF pIC50의 후보도 다른 지표에서 앞서 남았다. CHEMBL3474286은 pIC50 6.0856, affinity -7.13, CNN pose 0.7346으로 세 지표가 함께 높은 쪽에 있는 예다. 활성 단독 1위 CHEMBL4762239(pIC50 6.7346, 약 184.23 nM)는 DILI 0.5163과 hERG 0.6563으로 ADMET 기준에 걸렸고, affinity 단독 1위 CHEMBL1186358(pIC50 5.9223, 약 1,195.80 nM, 활성 순위 34)은 DILI 0.7638과 PAMPA_NCATS 0.4942로 걸렸다.

최종 10개의 구조가 공유하는 특징은 다음과 같다. 10개 중 9개는 고리형 scaffold를 갖고 CHEMBL2270423만 acyclic이다. piperidine, pyrrolidine 등 질소 헤테로고리가 여러 후보에 반복해 나타나고, 골격의 연결 길이와 치환기 종류에서 차이가 난다. CHEMBL3094059는 carbonyl이 붙은 작은 bicyclic 구조이고 CHEMBL4544438은 amide로 연결된 두 piperidine 고리 구조다. CHEMBL3742157은 다환 방향으로 가장 복잡한 쪽에 있고 CHEMBL1353032와 CHEMBL4522660은 방향족 고리를 포함한다. CHEMBL481856은 bicyclic ether 골격에 ester 치환이 있다. 치환기 크기와 극성 분포는 후보마다 다르며, 용해도 logS 값 역시 넓은 범위에 걸쳐 있다.

![그림 5. 159개의 활성-도킹 분포와 최종 검토 10개의 자리](figures/fig5_activity_docking.png){width=14}

그림 5. 159개의 활성-도킹 분포와 최종 검토 10개의 자리

![그림 6. 최종 10개의 ADMET endpoint 예측값](figures/fig6_admet.png){width=14}

그림 6. 최종 10개의 ADMET endpoint 예측값

![그림 7. 최종 검토 후보 10개의 화학 구조](figures/fig7_main_structures.png){width=14}

그림 7. 최종 검토 후보 10개의 화학 구조

### 3.7 탐색 공간 확장과 생성 후보

ChEMBL 목록 안의 후보만으로는 화학 공간이 제한될 수 있어, REINVENT 4로 기존 목록 밖의 화학 공간을 넓혔다. 기존 목록 밖을 탐색한 이유는 ChEMBL 분포에 없는 scaffold와 치환 패턴을 후보로 만들기 위해서이고, 넓힌 방법은 PubChem prior로 100개를 샘플링한 뒤 기존과 같은 Ro5·ADMET·용해도·용해도 필터를 다시 적용해 통과한 것만 도킹한 것이다.

REINVENT 4.8.24를 별도 환경(Python 3.11.18, torch 2.12.0+cpu, RDKit 2026.09.1)에서 CPU로 돌렸다. 설정은 PubChem prior, num_smiles 100, unique_molecules = true, randomize_smiles = true이며 명시적인 sampling seed가 없어 같은 분자의 재생성을 보장하지 않는다.

단계별 수는 요청 100개, sanitize 실패 6개를 뺀 CSV 94행, canonical 중복 7개를 뺀 유효·고유 87개, Ro5 통과 87개다. 87개 중 ADMET 통과 10개, 용해도 통과 41개이고 교집합 10개가 도킹 후보가 됐다. 41개는 ADMET 통과 10개의 다음 단계 수가 아니다. 최종 규칙은 도킹한 10개 중 mode 1 affinity 오름차순 상위 8개다. 생성 로그에 prior의 invalid hash 오류가 남아 있고 샘플링 자체는 끝났다.

| 순위 | ID | affinity (kcal/mol) | CNN pose score | 예측 logS |
|---:|---|---:|---:|---:|
| 1 | REINVENT_006 | -6.34 | 0.7726 | -2.2595 |
| 2 | REINVENT_066 | -6.14 | 0.8929 | -1.3923 |
| 3 | REINVENT_061 | -6.11 | 0.6868 | -3.2545 |
| 4 | REINVENT_089 | -6.10 | 0.7492 | -3.3211 |
| 5 | REINVENT_073 | -5.52 | 0.9513 | -2.8049 |
| 6 | REINVENT_019 | -5.25 | 0.8214 | -2.2487 |
| 7 | REINVENT_008 | -5.01 | 0.6780 | -2.3279 |
| 8 | REINVENT_059 | -4.66 | 0.6984 | -2.7258 |

도킹한 10개 중 최종 8개에 들지 않은 둘은 32번(-4.02, 0.8518)과 48번(-4.53, 0.8851)이다. 최종 후보의 affinity 범위 -6.34 ~ -4.66은 ChEMBL 후보의 중앙값 -6.72보다 높다. 생성 후보 쪽이 더 유리한 값을 낸 것이 아니다. 생성됐다는 것만으로 신규성이나 특허 회피가 확인된 것도 아니다.

![그림 8. 생성 후보의 점수](figures/fig8_reinvent_scores.png){width=14}

그림 8. 생성 후보의 점수

![그림 9. 생성 최종 후보 8개의 화학 구조](figures/fig9_reinvent_structures.png){width=14}

그림 9. 생성 최종 후보 8개의 화학 구조

## 4. 고찰

affinity와 CNN pose score가 서로 다른 순위를 낸다. r = 0.268이고 상위 5개 목록이 겹치지 않는다. 예: CHEMBL184522는 affinity 2위(-8.81)지만 pose score 0.4206이다. 활성 순위와 도킹 순위도 서로 다르다. affinity 1위 CHEMBL1186358의 활성 순위는 34위다. 세 지표를 합산한 점수는 만들지 않았다.

본 도킹에서는 CNN 점수를 쓰면서 재도킹에서는 끄고 돌렸다. 재도킹은 컨테이너에서 GPU가 인식되지 않아 CNN scoring을 껐다. 두 실행의 점수 체계가 같지 않다. EGFR은 affinity 1위 자세가 native 자세가 아니다. mode 1 RMSD 8.35 Å, mode 3가 1.24 Å이다. BACE1은 mode 1이 0.22 Å이다. 1M17은 wild type 구조다. 변이 양성 종양의 EGFR과 같지 않으므로 변이 특이적 결합을 말할 수 없다.

BACE1 억제제의 임상 개발에는 보고된 한계가 있다. 효과 부족 또는 안전성 문제로 중단된 사례가 있다. 이번 결과는 계산 기반 초기 후보다. 활성 모델은 수업의 사전학습 GNN이 아니다. checkpoint를 확보하지 못해 대체 회귀 모델 5종을 썼다. 주 모델 RF의 holdout MAE는 0.5912 pIC50 단위다. 활성 예측의 적용 범위가 넓지 않다. 후보와 학습 집합의 구조 일치 0건, 학습에 있는 골격 5건이다. 최근접 Tanimoto는 참고값이고 예측 정확도의 보증이 아니다. 골격 분할은 한 번만 했다. train 1,266 / test 247의 한 번 분할이며 조기 종료의 검증 집합은 내부 임의 분할이다. 환산 IC50은 별도 측정값이 아니다. 10^(9-pIC50)으로 바꾼 같은 예측값이다.

ADMET 기준은 프로젝트 규칙이다. 임상 안전성의 확정 기준이 아니다. BBB는 거르지 않고 참고값으로만 남겼고 뇌 노출은 확인하지 않았다. 최종 10개는 사후 탐색 결과다. 도킹 뒤에 ADMET를 적용해 14개를 추린 뒤 비지배 집합으로 10개를 남겼다. 사전에 검증된 선별이 아니다. 견본 집합과 본 과제 집합이 다르다. 견본은 대표 442개에서 121개가 통과했고 본 과제는 후보 450개에서 159개가 통과했다. 도킹한 159개 중 115개만 견본 통과 집합에 들고 5개는 견본 파일에 아예 없다.

생성 후보의 affinity가 ChEMBL 후보보다 낮지 않다. 최종 8개는 -6.34 ~ -4.66, ChEMBL 159개의 중앙값은 -6.72. 생성 모델 쪽이 더 유리한 값을 내지는 않았다. REINVENT 샘플링에 prior 오류 기록이 남아 있다. 로그에 invalid hash가 있고 샘플링은 끝났다. 모델 무결성이 확인된 것은 아니다. 병렬 시험은 성능 비교가 아니다. 12개 작업의 성공 수와 중복 검사만 있고 직렬 대비 시간·메모리 기록이 없다.

실패가 0건인 것은 실패를 합쳤기 때문이 아니다. 실패 기록 파일은 머리글만 있고, 159행 전부 status success·returncode 0이다. 계산 PC와 보고서 PC가 다르다. 설정 파일의 절대경로가 다른 사용자 폴더를 가리킨다. 단일 수용체 구조, 고정 seed, 한 번의 탐색 설정으로 얻은 값이다. protonation·호변체 처리와 탐색 설정에 따라 값이 달라질 수 있다.

GPU 미인식, deepchem 미설치, 설정 파일 경로 차이는 계산이 수행된 환경에 대한 사실이고, 점수 불일치·집합 불일치·근거 부족은 결과 해석에 관한 사실이다. 환경 문제는 설정을 바꾸면 해소되지만 결과 쪽 한계는 남는다.

## 5. 결론

BACE1 가상 스크리닝 파이프라인을 통해 ChEMBL 37 후보 512개 고정 해 표본에서 구조 규칙·용해도 예측·BACE1 활성 예측·분자 도킹·ADMET를 거쳐 최종 검토 후보 10개를 골랐고, REINVENT 생성 후보 8개와 비교했다. 주 표적은 BACE1(4FM7)이고 EGFR(1M17)은 재도킹 점검만 했다. 확인했거나 확인하지 못한 것은 다음과 같다.

확인한 것: 본 도킹 159개가 모두 성공했고 중복이 없다. affinity 중앙값은 -6.72 kcal/mol, 범위는 -9.24 ~ -4.26이다. CNN pose score 중앙값은 0.618, 범위는 0.1509 ~ 0.9354다. 두 점수는 서로 다른 순위를 내며 r = 0.268이다. 활성 모델 5종 중 RF의 holdout MAE는 0.5912 pIC50이다. 사후 ADMET 통과 14개, 비지배 검토 10개를 남겼다. REINVENT 생성 후보 8개의 affinity 범위는 -6.34 ~ -4.66이다.

확인하지 못한 것: 예측 pIC50을 실측 활성으로 확인하지 않았고, 환산 IC50(nM)은 단위 변환일 뿐이다. ADMET 예측을 안전성 판정으로 확인하지 않았다. Ro5 통과를 활성 유무로 확인하지 않았다. EGFR은 wild-type 구조이므로 변이 특이적 결합을 확인하지 않았다. REINVENT 모델 무결성은 확인하지 않았다. CPU 병렬 시험과 직렬 실행의 성능 비교는 확인하지 않았다.

다음 단계: 도킹과 ADMET를 통과한 10개 후보에 대해 실험적 활성 측정과 ADMET 검증, ChEMBL 목록 밖 scaffold의 추가 샘플링과 평가, protonation·호변체 처리 변경에 따른 도킹값 재점검이 필요하다.

## 참고문헌

1. UniProt: 인간 BACE1, P56817. https://www.uniprot.org/uniprot/P56817.html
2. PubMed: BACE1 억제제의 알츠하이머병 임상 개발과 한계 (2024 review). https://pubmed.ncbi.nlm.nih.gov/38943390/
3. UniProt: 인간 EGFR, P00533. https://www.uniprot.org/uniprotkb/EGFR_HUMAN
4. NCI: 비소세포폐암 치료 자료. https://www.cancer.gov/types/lung/hp/non-small-cell-lung-treatment-pdq
5. RCSB PDB: 1M17. https://www.rcsb.org/structure/1M17
6. RCSB PDB: 4FM7. https://www.rcsb.org/structure/4FM7
7. GNINA: https://github.com/gnina/gnina (v1.3.3)
8. REINVENT 4: https://github.com/MolecularAI/Reinvent (v4.8.24)
9. RDKit: https://www.rdkit.org (2026.09.2)

## 부록

### A. 재현 방법

이 보고서를 다시 만들려면 저장소 루트에서 `opencode run "$(cat skill/screening-report/PROMPT.txt)"`를 실행한다. `PROMPT.txt`는 이 파일을 읽고 보고서를 쓰라는 지시이며, 보고서의 내용은 이 파일이 정한다. 보고서 문장을 고칠 일이 생기면 `report.md`가 아니라 이 파일이나 `PROMPT.txt`를 고치고 다시 생성한다. 본 도킹 159행 전체 목록은 `experiment/docking/main_docking_results.csv`에 있다.

### B. 용어집

- 가상 스크리닝: 계산 방법으로 많은 화합물 중에서 표적에 결합할 가능성이 높은 후보를 좁히는 과정.
- BACE1: β-site amyloid precursor protein cleaving enzyme 1. APP를 절단해 amyloid-β 생성에 관여하는 β-secretase.
- EGFR: epidermal growth factor receptor. 활성화 변이 양성 NSCLC에서 억제 표적으로 검토된다.
- Ro5: Lipinski의 규칙을 단순화한 필터. 분자량 500 이하, logP 5 이하, 수소결합공여체 5 이하, 수소결합수용체 10 이하.
- Murcko 골격: 분자에서 곁사슬을 떼고 고리계와 그 연결 결합만 남긴 골격.
- pIC50: -log10(IC50/M). 값이 클수록 높은 활성 방향.
- affinity: GNINA가 출력하는 결합 점수(kcal/mol). 값이 낮을수록 유리한 방향.
- CNN pose score: GNINA의 CNN 기반 자세 신뢰도 점수. 결합 세기가 아니라 자세가native에 가까운 정도를 나타낸다.
- 비지배 집합: 여러 지표에서 다른 후보보다 모두 불리하지 않고 적어도 하나에서 더 좋은 후보들의 집합.
