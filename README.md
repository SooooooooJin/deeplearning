# 딥러닝 기말 프로젝트

ChEMBL 기반 화합물 후보를 구조 필터링, 예측 모델, ADMET, 분자 도킹으로 탐색한 수업 프로젝트입니다. 저장소에는 분석 코드와 재현에 필요한 소규모 결과 요약을 주차별로 정리합니다.

## 진행 내용

- 표적 후보 및 질병 맥락 근거 정리 (BACE1, EGFR)
- PDB 구조 준비 및 native ligand redocking 점검
- RDKit 기반 Ro5와 Bemis–Murcko scaffold 분석
- ChemBERTa/Chemprop 및 ESOL 기반 예측, ADMET-AI 결과 점검
- GNINA 병렬 docking과 REINVENT 후보 탐색
- `skill/screening-report/SKILL.md`를 이용한 결과 보고 규칙

## 폴더

- `experiment/`: 입력과 결과 요약, 실행 로그/구조 파일
- `skill/`: 보고서 생성 규칙
- `tools/`: 분석 및 재현 스크립트
- `docs/`: 인수인계 및 표적 근거
- `report/`: 보고서 산출물

## 주의

계산 결과는 초기 후보 우선순위이며 실험적 효능이나 안전성의 확정값이 아닙니다. API 키와 개인 인증정보는 저장하지 않습니다. 대용량 모델·데이터는 별도 다운로드 경로와 버전을 문서화합니다.
