<!-- Slide ppt/slides/slide1.xml -->
딥러닝 · 기말 프로젝트 실습 수업   목표와   역할   분담 1 사람 입력을 지시한다 에이전트 검색·계산·작성을 수행한다 사람 출력을 확인한다 어긋나면 보고서가 아니라 스킬을 고친다 수업이 끝나면 사람이 확인할 수 있어야 하는 세 가지 Q1 어떤 질병의 어떤 단백질을
대상으로 하는가? Q2 모델에 무엇을 넣었고,
어떤 출력값을 보고 남겼는가? Q3 내 대화 기록 없이도 Solar Pro 4가
근거를 찾아 보고서를 다시 쓰는가? 주황 칩 = 프롬프트에 그대로 넣을 용어 (예) RDKit(화학 계산 도구) 근거 URL 구조 그림 한 학기의 궁극적인 목표 가상 스크리닝 전 과정을 코딩 에이전트를 통해 자동화 한다.
(딥러닝 모델을 설치하고 실행하는 모든 과정 포함)

<!-- Slide ppt/slides/slide2.xml -->
시작 · 에이전트에게 말 거는 법 프롬프트 작성 요령 2 1 형식은 중요하지 않다 정리하려고 애쓰지 말고, 생각나는 대로 길게 적거나 말하듯 입력해도 된다. 2 있으면 더 좋은 것 주황   칩의   용어 (예:  RDKit ),  파일   이름 ,  원하는   출력 . 코딩 에이전트가 계속 실패했다고 답변이 온다면 ,  이 작업을 수행할 때 활용할 수 있는 도구를 물어보자 3 결과를 보고 덧붙인다 한  번에   완성하려   하지   말고 ,  출력을   확인하며  한  줄씩   보탠다 .   잘  모르겠으면  의견을 묻는 방식으로 프롬프트 작성하는 것도 도움이 됨 . 아는 용어를 넣어 풀어 쓴 프롬프트 “ EGFR  폐암 쪽으로 해  보려는데   Open Targets  같은 데서 찾아서  근거  URL 도 같이 달아서 후보 두 개만 알려 주고 ,  구조 그림은  RDKit 으로 그려 줘” 모르는 채로 그대로 물어보는 프롬프트 교수님이 질병 정보 찾아서 화합물을 선택하라고 하는데 뭐 해야 되는지 잘 못 알아들었음 .  질병 뭘  찾으라는데 ? 구조   그림은   그리면 좋다고 교수님이 이야기 했는데 ,  뭘로  그리는게  좋을까 ?   정돈하지 않은 프롬프트가 오히려 잘 작동한 것은 강의자의 경험이기도 하다. Andrej Karpathy도 SNS에서 음성으로 말하듯 입력한다고 언급했다. 첫 번째 예시에 들어 있는 말 Open Targets 근거 URL RDKit 사람이 확인 결과가 기대와 다르면 처음부터 다시 쓰지 말고, 한 줄 덧붙여 다시 요청한다.

<!-- Slide ppt/slides/slide3.xml -->
전체 지도 전체 흐름 3 1 준비 제출 규격
환경 확인 장 4–5 2 타겟·구조 질병 → 단백질
→ PDB 구조 장 6–7 3 후보 거르기 규칙으로 거르기
→ 골격별로
남기기 장 8–12 4 예측 모델 용해도 · 활성
· ADMET 장 13–14 5 도킹·병렬 GNINA
작업자 분리 장 15–20 6 스킬·보고서 SKILL.md 다듬기
→ Solar 재생 장 21–29 후보 수의 변화 (실습 ZIP의 실행 결과) 2,897,819 배포 파일 전체 → 512 표본 → 453 규칙 통과 → 442 골격당 1개 → 121 용해도 통과 사람이 직접 계산하는 단계는 없다. 매 단계에서 입력과 출력의 수가 맞는지만 확인한다.

<!-- Slide ppt/slides/slide4.xml -->
제출 규격 제출물의 세 폴더 4 experiment/ 계산 증거 계산을 돌려 ID별 입력·예측·판정, 단계별 개수, 그림 원자료를 저장.  실패한 계산도 기록 . 사람이 볼 것 ID와 수가 맞는가 skill/ 재생 지침 보고서 작성 지침(SKILL.md)과 데이터·코드의 상대경로를 작성. 다른 AI도 가능. 사람이 볼 것 지침대로 다시 돌리면 같은 수가 나오는가 report/ 최종 보고서 Solar Pro 4 가 스킬을 읽고
보고서(최대 20쪽,
DOCX 또는 PDF)를 생성.
견본: 실습 ZIP의 report/ 사람이 볼 것 어색하면 본문이 아니라  스킬을 고쳐 재생성 프롬프트에 넣을 말 experiment/ skill/ report/ SKILL.md 사람이 확인 GitHub에서 clone한 폴더 안에 세 폴더가 있는지 위치를 확인한다.

<!-- Slide ppt/slides/slide5.xml -->
준비 · Windows 환경 확인 (Windows) 5 입력 실습 ZIP을 푼 폴더 + chembl_37_id_smiles.zip (같은 위치) 에이전트가 수행 가상환경을 만들고 패키지를 설치한 뒤 screen.py → predict.py 실행 출력 experiment/check.html · model.html 참고  ·  에이전트가   터미널에서  실행하는   명령  ( 학생이   직접   입력하지   않아도   된다 ) py -3.14 -m venv .venv .\.venv\Scripts\python -m pip install -r requirements.txt .\.venv\Scripts\python screen.py chembl_37_id_smiles.zip .\.venv\Scripts\python predict.py 설치가 안 돼도 배포본에 결과(CSV·HTML)가 들어 있어, 화면과 CSV로 먼저 흐름을 따라갈 수 있다.
막히면 `py -0p`로 인터프리터부터 확인. 프롬프트에 넣을 말 venv requirements.txt screen.py 사람이 확인 check.html과 model.html을 열어 12·14번 장의 화면과 비교한다.

<!-- Slide ppt/slides/slide6.xml -->
질병 → 타겟 질병 → 타겟 탐색 6 입력 질병명 (하위유형까지)
예: EGFR 관련 비소세포폐암 에이전트가 수행 Open Targets에서 Associated targets 검색 → NCI·UniProt 근거 대조 → 후보 비교 출력 후보 단백질 2개 + 각각의 근거 종류와 URL 에이전트가 남겨야 할 한 줄 질병·하위유형 › 단백질·역할 › 조절 방향 › 근거 URL › 구조 ID 왜 하위유형까지? 폐암 전체가 아니라 EGFR 관련 비소세포폐암. NCI Drug Dictionary의 erlotinib 작용 설명과 UniProt P00533의 사람 EGFR 기능을 대조한다. 프롬프트에 넣을 말 Open Targets UniProt 근거 URL 하위유형 사람이 확인 근거 URL을 직접 열어 실제 근거인지 본다. AI 답변은 출처가 아니라 검색 단서다.

<!-- Slide ppt/slides/slide7.xml -->
타겟 → 구조 PDB 구조 선택과 wild type 7 입력 타겟 EGFR (이전 단계의 출력) 에이전트가 수행 RCSB PDB 1M17에서 사람 EGFR 여부·변이, 결합 리간드(AQ4 = erlotinib) 확인 출력 구조 ID · 리간드 ID · 결합 좌표(포켓 기준) wild type (WT)란? 자연계에서 가장 흔한 기준 형태, 즉 변이(mutation)가 없는 단백질. 변이가 있는 mutant와 구분한다. 프롬프트에 넣을 말 PDB 공결정 리간드 wild type mutant 사람이 확인 1M17은 wild type이다. 변이(mutation) 특이적 작용을 묻는다면 이 구조만으로는 답할 수 없다.

<!-- Slide ppt/slides/slide8.xml -->
계산량 줄이기 · 전체 그림 약물 유사성 규칙과 골격별 선택 2,897,819개를 전부 계산해도 된다. 자원이 부족하면 약이 될 가능성이 낮은 후보부터 줄인다. 입력 ChEMBL 전체
2,897,819행 에이전트가 수행 RDKit으로 ① Ro5로 거르고
② scaffold별 2~3개 선택 출력 후보 목록 + 제외 이유
+ 선택 규칙 1 규칙으로 거르기 (Ro5) 기준을 넘는 항목이 많은 후보를 뺀다. 경구 약물의 흡수 가능성을 보는 경험칙(Lipinski's Rule of Five, Ro5)이다. 2 골격별로 남기기 (scaffold) 공통 골격(scaffold)이 같은 후보끼리 묶고 그룹당 2~3개만 남긴다. 한 계열에 후보가 몰리지 않는다. 무작위 표본은 치우침은 없지만 약이 될 가능성과 무관하다. ①②는 RDKit(화학 구조를 계산하는 파이썬 라이브러리)으로 전체에 적용할 수 있고, 도킹·예측 모델보다 훨씬 가볍다. 프롬프트에 넣을 말 Ro5 RDKit scaffold별 2~3개 선택 규칙 사람이 확인 전체 → 통과 → 그룹 수 → 최종 후보 수와 제외 이유가 기록됐는가.

<!-- Slide ppt/slides/slide9.xml -->
후보 줄이기 ① 규칙으로 거르기 Lipinski's Rule of Five (Ro5) 9 분자량 (MW) > 500 Da RDKit  Descriptors.MolWt 계산 logP > 5 RDKit  Crippen.MolLogP 수소결합 주개 (HBD) > 5 RDKit  Lipinski.NumHDonors 수소결합 받개 (HBA) > 10 RDKit  Lipinski.NumHAcceptors 초과한 항목마다 위반 1개. 네 값 모두 RDKit으로 계산할 수 있다 → 요청문에 RDKit을 넣는다. 판정 연습 (가상 예) MW 510 · logP 5.2 · HBD 2 · HBA 6 →  2개 초과 . ‘위반 1개 이하 유지’ 규칙이면  제외 여기까지가 한계 경구 흡수 가능성을 보는 경험칙이다. 결합력·임상 효능은 판정하지 않고, 투여 경로가 다르면 기준도 재검토한다. 프롬프트에 넣을 말 Ro5 RDKit 계산 위반 수 제외 이유 예: “RDKit으로 Lipinski Ro5 위반 수를 계산하고, 위반 1개 이하만 남겨 줘. 제외 이유도 후보별로 저장해.” 사람이 확인 후보별 위반 수와 제외 이유가 파일에 남았는가.

<!-- Slide ppt/slides/slide10.xml -->
후보 줄이기 ② 골격별로 남기기 scaffold(골격) 10 곁가지가 달라도 골격은 같다  (Bemis–Murcko: 고리 + 고리를 잇는 연결부) 톨루엔  (곁가지 –CH₃) 에틸벤젠  (곁가지 –CH₂CH₃) 추출된 scaffold = 벤젠 둘 다 같은
그룹으로 묶인다 그룹당 2~3개 뽑기 그룹당 2~3개를 뽑고 규칙을 기록한다
(예: 위반 수 적은 순 → ID순)
약물 가능성은 예측·도킹 단계에서 판단한다 예외와 손실 고리 없는 구조는 한 그룹으로 묶여 다양성이 과소평가될 수 있다. 프롬프트에 넣을 말 scaffold Bemis–Murcko 대표 선택 규칙 사람이 확인 같은 골격의 대표가 가장 활성이 높다는 뜻은 아니다. 선택 규칙이 기록됐는가.

<!-- Slide ppt/slides/slide11.xml -->
후보 줄이기 ② · audit.csv 대표 442개 중 앞 3개 RDKit으로 추출한 scaffold 11 CHEMBL496737 원 구조 · scaffold 부분을 청록으로 강조 추출된 scaffold  c1ccc2c(c1)CCC1CCCCC21 CHEMBL5289226 원 구조 · scaffold 부분을 청록으로 강조 추출된 scaffold  (고리 2개 + 연결부) CHEMBL1989550 원 구조 · scaffold 부분을 청록으로 강조 추출된 scaffold  c1nnco1 프롬프트에 넣을 말 RDKit 시각화 scaffold 강조 PNG 저장 “audit.csv의 대표 3개 ID를 RDKit으로 시각화해 줘. 원 구조에서 scaffold를 강조하고, 추출된 scaffold도 옆에 그려 PNG로 저장해.” 사람이 확인 강조 부분이 audit.csv의 scaffold와 같은가.
요청이 없으면 SMILES 문자열만 나올 수 있다.

<!-- Slide ppt/slides/slide12.xml -->
실행 확인 ① 실습 ZIP의 단계별 후보 수 12 512 무작위 표본
ID 기반 고정 규칙 453 Ro5 위반 ≤ 1 ▼ −59  Ro5 기준 442 골격별 대표 ▼ −11  같은 골격 대표가 이미 있음 대표 442개는 아직 약효 후보 순위가 아니다. 같은 규칙이면 항상 같은 512개가 나온다.
예시는 골격당 1개, 과제는 8번 장의 2~3개 권장 프롬프트에 넣을 말 audit.csv status 집계 Ro5 위반 ≤ 1 사람이 확인 512 → 453 → 442가 counts.csv·audit.csv와 같은가. 전체 행 수는 ChEMBL 웹 집계와 다를 수 있다.

<!-- Slide ppt/slides/slide13.xml -->
모델 선택 모델의 입력·출력·판정 13 용해도 회귀 입력 SMILES → 분자 특성 6개 → MLP 출력 예측 logS = log₁₀(mol/L) 읽는 법 클수록 잘 녹는다고 예측 타겟 활성 입력 후보 분자 그래프 → GNN + 체크포인트 출력 예측 pIC₅₀ 읽는 법 큰 값 = 높은 활성 방향
동일 단백질·측정 조건에 맞춘 모델 필요 ADMET 분류 입력 SMILES → ADMET-AI 출력 endpoint의 양성 확률 읽는 법 양성이 ‘유해’인지 ‘흡수됨’인지
확인 후 임계값 결정 프롬프트에 넣을 말 입력·출력·판정 logS pIC₅₀ ADMET-AI 사람이 확인 버전·학습 대상·단위·점수 방향이 적혔는가. 다른 척도의 값은 더하지 않는다.

<!-- Slide ppt/slides/slide14.xml -->
실행 확인 ② 예측값에서 후보 판정까지 14 1 학습 ESOL 측정값으로 은닉층 32·16 MLP 학습, 골격 그룹을 나눠 평가 2 판정 예측 logS ≥ −4 이면  유지 . ID·예측값·판정은 solubility.csv 3 신뢰도 MAE 0.70은 평가셋의 평균 절대오차.  경계 근처는 불확실 프롬프트에 넣을 말 scaffold 그룹 분리 MAE logS ≥ −4 사람이 확인 442 → 121개. 121개가 EGFR에 결합하거나 안전하다는 결론은 낼 수 없다.

<!-- Slide ppt/slides/slide15.xml -->
도킹 준비 · 실습실 PC Docker Desktop 실행 15 Docker Desktop은 GNINA를 실행할 환경을 제공하는 앱이다.
OpenCode를 열어도 이 앱이  자동으로 켜지지는 않는다. 시작 메뉴
Docker Desktop 엔진 실행
상태 확인 왼쪽 메뉴
Images 가운데 목록에서
gnina/gnina 찾기 목록에 보여야 하는 이름 gnina/gnina        태그:  latest 프롬프트에 넣을 말 Docker Desktop gnina/gnina 사람이 확인 Images 목록에 gnina가 있으면 다시 받지 않는다. 켜 둔 채 OpenCode에서 도킹을 시작한다.

<!-- Slide ppt/slides/slide16.xml -->
도킹 준비 · 개인 노트북 GNINA 이미지 받기 16 Docker Hub  hub.docker.com/r/gnina/gnina 1 Docker Desktop을 켜고 위 페이지를 연다 2 오른쪽 Tag summary 아래 명령을 PowerShell에 입력 3 끝나면 Images로 돌아가 가운데 목록 확인 docker pull gnina/gnina 프롬프트에 넣을 말 docker pull gnina/gnina 사람이 확인 Images에 gnina가 보이는가. 이미지는 약 22 GB이니 여유 공간을 먼저 본다.

<!-- Slide ppt/slides/slide17.xml -->
도킹 준비 수용체와 리간드 준비 17 1 수용체 PDB에서 타겟·도메인·
사슬·변이를 확인.
공결정 리간드는
 별도 저장 하고
수용체에서 제거.
보조인자·물은 역할을
보고 처리. 2 자리와 후보 공결정 리간드의
 실제 결합 좌표 가
탐색 상자의 기준.
후보 SMILES는
양성자화·3D 좌표 등을
준비해 후보 SDF로 저장. 3 작은 검증 원래 리간드를 먼저
 재도킹 해 알려진 자세와
겹쳐 본다.
맞는 자리가 없으면
임의 좌표를 찍지 말고
다른 구조·근거를 찾는다. 프롬프트에 넣을 말 공결정 리간드 재도킹 탐색 상자 SDF 사람이 확인 재도킹한 자세가 원래 리간드와 겹치는가. GNINA 버전을 확인하고 소수 후보로 시작한다.

<!-- Slide ppt/slides/slide18.xml -->
도킹 출력 GNINA 출력과 자세(pose) 18 affinity −8.51 kcal/mol
낮을수록 선호 CNN pose score 0.9790 0~1
높을수록 선호 두 지표의  의미는 다르다 .
3ERK/SB4 재도킹 출력(W2)이며  1M17 결과가 아니다. 프롬프트에 넣을 말 affinity CNN pose score 대표 자세 규칙 사람이 확인 후보별 대표 자세 규칙·SDF·실패 ID가 저장됐는가. 점수는 실험 결합력이 아니다.

<!-- Slide ppt/slides/slide19.xml -->
계산 시간 직렬 처리와 병렬 처리 19 직렬 · 1명 A  2분 B  2분 C  2분 D  2분 총 8분 병렬 · 2명 A  2분 C  2분 작업자 1 B  2분 D  2분 작업자 2 이상적으로 4분 실제로는 준비·파일 저장·자원 경쟁 때문에 더 걸릴 수 있다.
B의 입력이 A의 점수에 의존하지 않을 때만 쓸 수 있다. 안전한 합치기:  worker별 다른 파일에 ID와 결과 저장 → ID로 합치기 → 입력 ID 집합과 비교 프롬프트에 넣을 말 병렬 worker별 파일 ID로 합치기 사람이 확인 입력 ID 집합 = 성공 + 실패인가. 누락·중복이 없고 1개 작업자 결과와 같은가.

<!-- Slide ppt/slides/slide20.xml -->
병렬화 연습 병렬화 적용 판단 20 1 분리 12개 ID를
 겹치지 않는 6개씩 
나눈다.
같은 수용체·포켓·설정,
후보별 같은 seed.
출력 파일명에
후보 ID를 넣는다. 2 비교 직렬과 2작업자의
 전체 경과시간 · 
 메모리 · 실패 수 를
적는다.
한 GPU가 이미 바쁘면
작업자를 늘리지 말고
배치 크기를 조정. 3 통과 조건 12개 입력 =
성공 ID + 실패 ID,
 중복 0개 .
동일 환경의 예측값도
허용 오차 안에서 일치.
속도만 빨라진 것은
성공이 아니다. 프롬프트에 넣을 말 작업자(worker) 수 같은 seed 배치 크기 사람이 확인 GPU 하나에 작업자 4개를 띄웠더니 느려졌다면? 먼저 1개와 같은 입력으로 비교한다.

<!-- Slide ppt/slides/slide21.xml -->
스킬 · 제작 스킬(SKILL.md)의 역할 21 skill/screening-report/SKILL.md --- name: screening-report description: 기말 보고서 또는   결과 감사 요청에 사용 --- experiment/audit.csv에서 대표 행을 세어 counts.csv 마지막 수와 비교하라. 다르면 보고서를 쓰지 말고 원인 파일을 알려라. 입력 “skill/screening-report/SKILL.md를 만들어 줘. 표지는 name·description 한 줄씩, 본문에는 검산 규칙과 중단 조건을 넣어.” 에이전트가 수행 skill/에 SKILL.md 저장.
OpenCode는 opencode.json의
skills.paths로 이 폴더를 읽는다. 출력 원본(skill/)과 등록본(.opencode/skills/)
두 사본. 원본을 고치면 사본도 갱신 프롬프트에 넣을 말 SKILL.md description 검산 규칙 중단 조건 사람이 확인 표지에 name·description이 있고, 본문에 ‘다르면 중단’ 규칙이 있는가.

<!-- Slide ppt/slides/slide22.xml -->
스킬 · 확인 스킬 인식과 실행 확인 22 OpenCode  (기본) 프로젝트 루트에서 opencode → /skills → screening-report 검색
이름과 설명까지 확인 Codex  (참고) 다른 에이전트를 쓸 때: codex 실행 → $screening-report
또는 /skills → List skills. [Skill] 표시 확인 프롬프트에 넣을 말 $screening-report /skills 사람이 확인 [Skill] 표시는 발견 성공일 뿐이다. 숫자가 맞아야 실행 성공이다. (OpenCode 2.1.4 · Codex 0.170.0)

<!-- Slide ppt/slides/slide23.xml -->
스킬 · 진단 스킬 문제 진단 23 1 목록에 없음 □ 폴더가 프로젝트 루트인가?
□ SKILL.md.txt 가 아닌가?
□ --- 경계, name 확인
→ 등록 위치 점검, CLI 재시작 2 목록에 있음 새 대화에서 스킬을 선택하고 요청:
“보고서 전에 입력 파일 두 개, 대표 수, 앞 3개 ID를 말해 줘”
→  audit.csv로 직접 대조 3 숫자가 다름 거짓 성공으로 넘기지 않는다. 
□ 원본/등록본 차이
□ 이전 실행 파일
□ 단계 정의
누락 파일이 있으면
계산·경로부터 수정 검산 정답 대표 수 442 CHEMBL496737 CHEMBL5289226 CHEMBL1989550 프롬프트에 넣을 말 audit.csv 직접 대조 대표 수 앞 3개 ID 사람이 확인 실습 ZIP에서는 에이전트의 말이 아니라 audit.csv의 대표 수 442와 첫 ID 3개로 직접 대조한다.

<!-- Slide ppt/slides/slide24.xml -->
스킬 · slop(근거 없이 그럴듯한 AI 문장)을 만드는 조건과 막는 규칙 좋은 보고서의 기준 24 정확성  ·  내용이 맞는가 조건   계산 파일을 읽지 않고 쓰게 둔다 규칙   실제 결과 파일의 수만 쓴다. 파일이 없으면 중단 조건   기준과 한계를 알려 주지 않는다 규칙   근거 이상의 결론 금지. 한계 문장을 넣는다 조건   제외·실패를 적게 하지 않는다 규칙   후보별 제외 이유와 실패 기록을 남긴다 가독성  ·  사람이 읽기 편한가 조건   결론의 순서와 분량을 정하지 않는다 규칙   핵심 결론을 앞에, 한 문단에 한 메시지 조건   그림·표를 요청하지 않는다 규칙   주장마다 그림·표로 뒷받침 (예: RDKit 구조 그림) 조건   표기 규칙을 주지 않는다 규칙   용어는 처음에 풀어 쓰고, ID 나열은 표·부록으로 프롬프트에 넣을 말 정확성 가독성 한계 문장 그림·표 사람이 확인 숫자가 audit.csv와 맞는가.
견본: 실습 ZIP의 report/final.docx

<!-- Slide ppt/slides/slide25.xml -->
스킬 · 보고서가 아니라 스킬을 고친다 스킬 다듬기 루프 25 ① 생성 스킬을 읽고 보고서를 만든다 ② 점검 정확성·가독성 기준으로 점검 ③ 스킬 수정 원인에 맞는 규칙 한 줄을 SKILL.md에 추가 ④ 재생성 새 세션에서 같은 ID·수가 나오는지 재검산 증상 실습 ZIP에서 보고서의 대표 수가  442가 아니다 .

본문을 손으로 고치면 다음 재생성 때 사라지고, 같은 오류가 되풀이된다. SKILL.md에 넣는 한 줄 experiment/audit.csv에서 대표 행을 세어 counts.csv 마지막 수와 비교하라. 다르면 보고서를 쓰지 말고 원인 파일을 알려라. 결과 다시 생성하면 대표 수  442 , 첫 ID 3개가 같게 나온다.

문장까지 같을 필요는 없다. 프롬프트에 넣을 말 중단 조건 검산 규칙 재생성 사람이 확인 고친 뒤 새 세션에서 후보 ID·단계별 수·표의 근거가 일치하는가.

<!-- Slide ppt/slides/slide26.xml -->
최종 작성 환경 OpenCode 기본 설정 26 이 수업의 기본 환경은 OpenCode이다. opencode.json  (프로젝트 루트, 실습 ZIP에 포함) {   "$schema": "https://opencode.ai/config.json",   "skills": { "paths": ["./skill"] } } 이 설정이 하는 일 skills.paths가 ./skill이므로, OpenCode가 skill/ 폴더의 스킬(screening-report)을  프로젝트 안에서 직접 찾는다.  별도 설치 없이 폴더만 있으면 된다. 1 실행 프로젝트 루트에서 opencode 실행 2 스킬 확인 /skills 에서 screening-report와 설명 확인 3 모델 선택 /models에서 Solar Pro 4 선택.
API 키는 /connect에만 입력하고
스킬·GitHub·스크린샷에 넣지 않는다. 프롬프트에 넣을 말 opencode.json /skills /models 사람이 확인 /skills에 screening-report가, 하단에 모델명이 보이는가.

<!-- Slide ppt/slides/slide27.xml -->
선택 · 관심 있는 경우에만 Pi (선택) 27 선택 사항: 기본 환경은 OpenCode이다. 다른 에이전트 환경이 궁금한 경우에만 Pi에서 같은 모델을 시험해 본다. Pi  /  /model 선택창 > solar-pro4 → ✓ solar-pro4 (Solar Pro 4) [upstage] · default    Model Name: Solar Pro 4    Model catalogs refreshed.    Enter to select · Ctrl+S to set as default · Escape/Ctrl+C to cancel 1 models.json 병합 수업용 Pi 학생가이드대로 ~/.pi/agent/에  병합 . 기존 파일을 덮어쓰지 않는다. 2 로그인과 모델 pi 실행 → /login → Upstage 인증 → /model에서 solar-pro4 → /thinking low 3 확인 하단의 provider와 모델명을 확인한다. 보고서 생성이 검증된 것은 아니다. 프롬프트에 넣을 말 upstage / solar-pro4 /login /thinking low 사람이 확인 하단에 provider와 모델명이 보이는가. API 키는 /login에만 입력한다.

<!-- Slide ppt/slides/slide28.xml -->
최종 작성 · 검산 Solar 요청문의 파일·행동·중단 조건 28 입력 예시 “skill/screening-report/SKILL.md를 열고 그대로 수행해. experiment의 실제 예측 파일만 읽고,  누락되면 생성을 중단 해.” 파일 · 행동 · 중단 조건 출력 예시 “질병·타겟 근거,
모델별 입출력·선정 이유,
단계별 수, 최종 구조·한계,
확장 방법(해당 시)을 담아
 report/final.docx 로 저장해.” 담을 항목 + 저장 위치 재생 시험 새 폴더에 저장소를
clone하고  새 Solar 세션 으로
반복. 후보 ID · 단계별 수 ·
표의 근거가 일치하는지 검사.
문장까지 같을 필요는 없다. 숫자·ID가 같으면 성공 프롬프트에 넣을 말 파일 경로 행동 중단 조건 저장 위치 사람이 확인 파일이 있는지가 아니라, 보고서의 수치·그림·구조가 실제 계산 결과와 대응하는가.

<!-- Slide ppt/slides/slide29.xml -->
제출 직전 제출 직전 네 가지 증거 29 ✓ 과학적 근거 질병·타겟·구조 출처, 최종 후보 구조와 ID. 확장했다면 REINVENT 등 방법과 새 구조의 평가 기준. ✓ 계산 근거 원자료 → 필터별 수 → 예측값 → 최종 판정을  한 ID로 역추적 . 모델 다양성은 자원 한계와 선택 이유로. ✓ 가독성 matplotlib 그림·표가 핵심을 설명하는가? 동점 시  짧고 명료한  보고서가 유리. ✓ 재현성 clone한 폴더의 세 폴더 + 새 Solar 세션 재생 확인. 배점 (100점) 모델 활용 다양성 30 보고서 가독성 30 스킬 재현성 20 추가 점수 20 프롬프트에 넣을 말 REINVENT(확장 시) matplotlib 사람이 확인 짝과 교환: 입력 파일 두 개·대표 수·앞 3개 ID가 맞는가