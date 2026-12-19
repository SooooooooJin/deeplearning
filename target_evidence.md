# 표적 근거 정리

작성일: 2026-11-27  
프로젝트 후보 표적: BACE1, EGFR  
공통 조절 방향: 억제(inhibition)

## 보고서 표 1 초안

| 질병/적응증 | 표적 단백질 | 종/식별자 | 조절 방향 및 근거 | 구조 출처 |
|---|---|---|---|---|
| 알츠하이머병 | BACE1 (β-site amyloid precursor protein cleaving enzyme 1; β-secretase 1) | Homo sapiens; UniProt P56817; ChEMBL target ID CHEMBL4822 | 억제. BACE1은 amyloid-β 생성의 시작 단계에서 APP를 절단한다. BACE1 억제는 Aβ 생성을 낮추려는 기전의 표적이다. | BACE1 구조는 아직 확정 전. 후보 PDB의 종·변이·해상도·공결정 리간드를 확인해 선택한다. |
| EGFR 변이 양성 비소세포폐암(NSCLC) | EGFR (epidermal growth factor receptor; ErbB1/HER1) | Homo sapiens; UniProt P00533; ChEMBL target ID CHEMBL203 | 억제. EGFR 활성화 변이가 있는 일부 NSCLC에서 EGFR tyrosine kinase inhibitor가 표적 치료로 쓰이며 임상 근거가 있다. 적응증은 폐암 전체가 아니라 EGFR 변이 양성 NSCLC로 한정한다. | PDB 1M17: 인간 EGFR kinase domain, wild type, X-ray 2.60 Å, erlotinib 공결정. |

## 근거와 해석

### BACE1 — 알츠하이머병 — 억제

BACE1은 APP에서 amyloid-β(Aβ) 생성으로 이어지는 경로의 첫 절단을 수행하는 β-secretase다. 따라서 BACE1 효소 활성을 억제해 Aβ 생성을 낮추려는 표적 가설은 생물학적으로 타당하다. 단, 이것은 기전상의 근거이며 임상적 치료 효과가 입증됐다는 뜻은 아니다.

임상 한계: BACE1 억제제는 Aβ 지표를 낮추더라도 임상시험이 효과 부족 또는 안전성 문제로 중단된 사례가 있다. BACE1은 AβPP 외 다른 기질도 절단하므로, 비표적효과와 기전 기반 부작용을 고려해야 한다. 보고서에서는 이번 계산 결과를 초기 계산 후보로만 해석한다.

### EGFR — EGFR 변이 양성 NSCLC — 억제

NCI의 NSCLC 치료 자료는 활성화 EGFR 변이가 있는 일부 환자에게 EGFR tyrosine kinase inhibitor가 유효한 표적 치료가 될 수 있다고 정리한다. 따라서 프로젝트 문구는 “폐암에서 EGFR 억제”보다 **“EGFR 변이 양성 NSCLC에서 EGFR 억제”**가 더 정확하다. 모든 폐암이 EGFR 의존성인 것은 아니다.

계획서의 백업 구조 1M17은 인간 EGFR kinase domain의 wild-type 결정 구조이며 해상도는 2.60 Å다. 공결정 억제제 erlotinib이 있어 native ligand 재도킹을 확인할 수 있는 구조다. 주의: 1M17의 wild-type 구조는 변이 양성 종양의 EGFR 변이 구조와 동일하지 않다. 이 구조로 재도킹하면 야생형 kinase 결합 자세 재현을 검증하는 것으로 기술하고, 변이 특이적 결합·효능을 입증한 것으로 해석하지 않는다.

## 출처 URL — 열기 확인

아래 근거 링크는 2026-11-27에 브라우저에서 직접 열리는지 확인했다.

### BACE1

- [UniProt: 인간 BACE1, P56817](https://www.uniprot.org/uniprot/P56817.html) — 단백질명, 인간 단백질 식별자 및 APP 절단 기능.
- [PubMed: BACE1 억제제의 알츠하이머병 임상 개발과 한계 (2024 review)](https://pubmed.ncbi.nlm.nih.gov/38943390/) — BACE1이 Aβ 생성을 시작하는 효소이며, 임상시험이 효과 부족 또는 안전성 문제로 중단된 점을 검토.

### EGFR

- [UniProt: 인간 EGFR, P00533](https://www.uniprot.org/uniprotkb/EGFR_HUMAN) — 인간 EGFR 단백질명과 UniProt 식별자.
- [NCI: 비소세포폐암 치료 자료](https://www.cancer.gov/types/lung/hp/non-small-cell-lung-treatment-pdq) — 활성화 EGFR 변이가 있는 NSCLC 환자에서 EGFR TKI 치료 근거. 페이지 내 “EGFR tyrosine kinase inhibitors (TKIs) with or without chemotherapy (for patients with EGFR variants)” 절 참조.
- [RCSB PDB: 1M17](https://www.rcsb.org/structure/1M17) — 인간 wild-type EGFR kinase domain, 2.60 Å X-ray 구조, 공결정 erlotinib 확인.

## 제출 문서에 넣을 짧은 문장

- **BACE1:** “BACE1은 APP의 β-secretase 절단을 시작해 amyloid-β 생성에 관여하므로 억제 표적으로 선정했다. 다만 BACE1 억제제 임상시험은 효과 부족 또는 안전성 문제로 중단된 바 있어, 본 프로젝트의 계산 결과는 치료효과가 아니라 초기 후보 탐색으로 해석한다.”
- **EGFR:** “EGFR 활성화 변이가 있는 일부 비소세포폐암에서는 EGFR 억제제가 표적 치료로 사용되므로 EGFR을 억제 표적으로 선정했다. 구조 재도킹에는 인간 wild-type EGFR–erlotinib 구조 1M17을 사용하며, 이 검증만으로 변이 특이적 효능을 주장하지 않는다.”

## ChEMBL 검색 키워드

- BACE1: `CHEMBL4822`, `Beta-secretase 1`, `P56817`
- EGFR: `CHEMBL203`, `Epidermal growth factor receptor erbB1`, `P00533`
- [ChEMBL compounds 탐색 페이지](https://www.ebi.ac.uk/chembl/explore/compounds/) — 화합물 ID, 구조, bioactivity 및 assay 문헌 검색.
- [ChEMBL targets 탐색 페이지](https://www.ebi.ac.uk/chembl/explore/targets/) — target name/accession으로 표적 검색. 표적 ID는 페이지의 검색창에서 위 ID 또는 단백질명으로 찾는다.
