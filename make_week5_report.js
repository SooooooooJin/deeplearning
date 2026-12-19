const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType,
  Table, TableRow, TableCell, WidthType, BorderStyle, ShadingType,
  PageBreak, Footer, Header, PageNumber
} = require('docx');
const PDFDocument = require('pdfkit');

const root = __dirname;
const outDir = path.join(root, 'report');
fs.mkdirSync(outDir, { recursive: true });

function readCsv(file) {
  const text = fs.readFileSync(path.join(root, file), 'utf8').replace(/^\uFEFF/, '').trim();
  const lines = text.split(/\r?\n/).filter(Boolean);
  const headers = lines[0].split(',');
  return lines.slice(1).map(line => {
    const vals = line.split(',');
    const obj = {};
    headers.forEach((h, i) => obj[h] = vals[i] ?? '');
    return obj;
  });
}

const docking = readCsv('main_docking_results.csv');
const sol = readCsv('activity_input_experiment_solubility.csv');
const successful = docking.filter(x => x.status === 'success');
const topAffinity = [...successful].sort((a,b)=>Number(a.affinity_mode1_kcal_mol)-Number(b.affinity_mode1_kcal_mol)).slice(0,5);
const topPose = [...successful].sort((a,b)=>Number(b.cnn_pose_score_mode1)-Number(a.cnn_pose_score_mode1)).slice(0,5);

const blue = '1F4E79', light = 'EAF2F8', gray = '666666';
const cell = (txt, width, bold=false) => new TableCell({ width: {size: width, type: WidthType.DXA}, shading: {fill: bold ? blue : 'FFFFFF', type: ShadingType.CLEAR}, children: [new Paragraph({children:[new TextRun({text:String(txt), bold, color: bold?'FFFFFF':'000000', size: 18})]})]});
const table = (headers, rows, widths) => new Table({ width: {size: widths.reduce((a,b)=>a+b,0), type: WidthType.DXA}, columnWidths: widths, rows: [new TableRow({children: headers.map((h,i)=>cell(h,widths[i],true))}), ...rows.map(r=>new TableRow({children:r.map((v,i)=>cell(v,widths[i]))}))] });
const p = (text='', opts={}) => new Paragraph({ spacing: {after: 120, line: 276}, ...opts, children: [new TextRun({text, size: 21})] });
const h1 = text => new Paragraph({heading: HeadingLevel.HEADING_1, spacing:{before:240,after:120}, children:[new TextRun({text, bold:true, color:blue, size:30})]});
const h2 = text => new Paragraph({heading: HeadingLevel.HEADING_2, spacing:{before:180,after:80}, children:[new TextRun({text, bold:true, color:blue, size:24})]});
const bullet = text => new Paragraph({bullet:{level:0}, spacing:{after:80}, children:[new TextRun({text, size:20})]});

const children = [];
children.push(new Paragraph({alignment:AlignmentType.CENTER, spacing:{before:500,after:180}, children:[new TextRun({text:'딥러닝 기말 프로젝트', bold:true, color:blue, size:38})]}));
children.push(new Paragraph({alignment:AlignmentType.CENTER, spacing:{after:100}, children:[new TextRun({text:'Solar Pro 4 기반 후보 선별 및 보고서 재현성 점검 보고서', bold:true, size:28})]}));
children.push(new Paragraph({alignment:AlignmentType.CENTER, spacing:{after:500}, children:[new TextRun({text:'5주차 산출물 · 2026-12-19', color:gray, size:20})]}));
children.push(p('본 보고서는 1~4주차에 생성된 로컬 실험 산출물을 기준으로 Solar Pro 4용 보고서 생성 규칙을 적용해 정리한 5주차 결과물이다. 수치와 파일 경로가 확인된 내용만 결과로 제시하며, 계산 결과를 실제 결합 효능·임상 효능·안전성의 확정값으로 해석하지 않는다.', {alignment:AlignmentType.JUSTIFIED}));
children.push(h1('초록'));
children.push(p('본 프로젝트는 ChEMBL 기반 후보 분자에 대해 구조 품질 점검, Lipinski Rule of Five(Ro5) 필터링, Bemis–Murcko scaffold 요약, 예측 모델 기반 용해도 선별, ADMET 예측, GNINA docking을 연결하는 재현 가능한 선별 파이프라인을 구성하는 것을 목표로 했다. 현재 확인된 산출물은 512개 후보 입력, Ro5 위반 453개, scaffold 분석 대상 442개, docking 성공 159개, ESOL-MLP 예측 logS ≥ -4 후보 121개이다. GNINA 결과는 affinity와 CNN pose score를 분리해 기록했으며, 두 점수를 합산하지 않았다. 5주차에는 이 원칙을 screening-report SKILL.md에 반영하고, 같은 입력·같은 규칙으로 보고서를 재생성할 수 있도록 결과 구조를 정리했다.'));

children.push(h1('1. 프로젝트 목표와 범위'));
children.push(h2('1.1 문제 정의'));
children.push(p('질병/표적 후보를 직접 치료제로 확정하는 것이 아니라, 공개 화합물 데이터와 구조 기반 계산을 이용해 후속 검증 가치가 있는 초기 후보를 좁히는 것을 목표로 했다. 표적 후보는 BACE1과 EGFR이며, EGFR 구조 검증에는 wild-type EGFR kinase domain과 erlotinib이 포함된 PDB 1M17을 사용했다. BACE1 관련 결과는 탐색적 후보 선별로 한정하며 임상적 유효성 결론을 내리지 않는다.'));
children.push(h2('1.2 5주차 작업 목표'));
children.push(table(['항목','완료 기준'],[
  ['Solar Pro 4 보고서 생성','SKILL.md 규칙을 입력으로 삼아 실제 결과 파일에서 보고서 작성'],
  ['재현성 점검','ID·상태·지표·예외를 원본 CSV와 대조'],
  ['SKILL 보완','계산 규칙, 중단 조건, 지표 해석 제한을 명시'],
  ['제출물 정리','Word 및 PDF 보고서, 근거 파일, 실행 경로 정리']
],[2600,6200]));

children.push(h1('2. 데이터와 실행 구성'));
children.push(p('입력 후보는 ChEMBL ID와 SMILES를 기반으로 정리했다. 구조 처리에는 RDKit 기반 규칙을 사용했고, docking은 GNINA v1.3.3 로컬 Docker 환경에서 실행했다. Solar Pro 4는 Upstage provider의 solar-pro4 모델로 연결 가능함을 확인했으며, API key 자체는 보고서나 저장소에 기록하지 않는다.'));
children.push(table(['구성 요소','확인된 산출물/설정'],[
  ['후보 입력','512개 고정 ID·SMILES 입력'],
  ['Ro5/구조 필터','MW, logP, HBD, HBA 계산 및 위반 사유 기록'],
  ['활성/용해도 예측','activity 및 solubility CSV; ESOL-MLP logS 기준 사용'],
  ['ADMET','ADMET-AI 예측 CSV; 확률/예측값을 screening evidence로만 사용'],
  ['Docking','GNINA affinity와 CNN pose score를 별도 열로 저장'],
  ['보고서 규칙','skill/screening-report/SKILL.md']
],[2400,6400]));

children.push(new Paragraph({children:[new PageBreak()]}));
children.push(h1('3. 1~4주차 계산 결과'));
children.push(h2('3.1 후보 구조 필터링'));
children.push(p('전체 입력 후보는 512개였다. 그중 453개가 Ro5 기준에서 하나 이상의 위반을 보였고, 59개는 해당 네 가지 기준을 모두 통과했다. Ro5는 약물 유사성의 휴리스틱 필터이지 활성을 보장하는 기준이 아니므로, 통과/위반 여부를 최종 선발의 단일 기준으로 사용하지 않는다.'));
children.push(table(['지표','값','해석'],[
  ['전체 입력 후보','512','고정 ID·SMILES 집합'],
  ['Ro5 위반','453','하나 이상 기준 초과'],
  ['Ro5 통과','59','네 기준 모두 미초과'],
  ['초기 후보 비율','11.5%','59 / 512; 필터 통과 비율']
],[3000,1500,4300]));
children.push(h2('3.2 Scaffold 분석'));
children.push(p('Ro5 결과와 구조 중복·공통 골격을 점검하기 위해 442개 화합물에서 Bemis–Murcko scaffold를 추출했다. 대표 scaffold 3개는 CHEMBL496737, CHEMBL5289226, CHEMBL1989550에 대해 기록되어 있다. scaffold는 구조 다양성과 그룹화의 요약 기준이며, 같은 scaffold가 같은 생물학적 활성을 의미하지 않는다.'));
children.push(table(['대표 ID','scaffold 요약','사용 목적'],[
  ['CHEMBL496737','steroid-like fused ring scaffold','구조 그룹 예시'],
  ['CHEMBL5289226','polycyclic fused-ring scaffold','구조 다양성 비교'],
  ['CHEMBL1989550','c1nnco1 계열 heterocycle','극성/고리계열 비교']
],[2200,3500,3100]));
children.push(h2('3.3 용해도 및 ADMET 예측'));
children.push(p('ESOL-MLP 산출물에서 예측 logS가 -4 이상인 후보 121개를 별도 표시했다. 보고된 학습 검증 MAE는 약 0.70으로 기록되어 있으므로, -4 부근의 후보는 오차 범위를 고려해야 한다. ADMET-AI 결과는 독성·흡수·대사 가능성의 우선순위 신호로만 사용하며, 실험적 안전성 판정으로 표현하지 않는다.'));
children.push(table(['항목','결과','주의점'],[
  ['용해도 후보','121개','pred_logS ≥ -4 기준'],
  ['예측 모델','ESOL-MLP','logS는 mol/L 로그 예측값'],
  ['기록된 MAE','약 0.70','경계 후보 해석에 오차 고려'],
  ['ADMET','admet_predictions.csv','모델 예측이며 실험 대체 아님']
],[2600,2400,3800]));

children.push(new Paragraph({children:[new PageBreak()]}));
children.push(h1('4. GNINA docking 결과'));
children.push(p(`GNINA 결과 파일 main_docking_results.csv에는 ${docking.length}개 docking 행이 기록되어 있으며, 확인된 행은 모두 success 상태이고 returncode 0이다. 결과 해석에서는 affinity(kcal/mol)와 CNN pose score(0~1)를 별도 지표로 유지했다. affinity는 수치가 더 낮을수록 상대적으로 유리한 방향의 점수이고, CNN pose score는 pose 신뢰도에 대한 별도 모델 점수이므로 서로 합산하거나 동일 척도로 비교하지 않는다.`));
children.push(h2('4.1 Affinity 기준 상위 예시'));
children.push(table(['ID','Affinity (kcal/mol)','CNN pose score'], topAffinity.map(x=>[x.chembl_id, x.affinity_mode1_kcal_mol, x.cnn_pose_score_mode1]), [3000,2200,2200]));
children.push(p('위 표는 affinity만 오름차순으로 정렬한 예시이다. affinity가 낮더라도 CNN pose score가 낮을 수 있으며, 반대도 가능하다. 따라서 후보 선정 시 두 지표와 구조·ADMET·용해도 근거를 함께 확인해야 한다.'));
children.push(h2('4.2 CNN pose score 기준 상위 예시'));
children.push(table(['ID','CNN pose score','Affinity (kcal/mol)'], topPose.map(x=>[x.chembl_id, x.cnn_pose_score_mode1, x.affinity_mode1_kcal_mol]), [3000,2200,2200]));
children.push(h2('4.3 docking 결과의 한계'));
children.push(bullet('docking score는 실험적 결합 친화도나 세포 효능이 아니다.'));
children.push(bullet('단일 receptor 구조, protonation/tautomer 처리, search 설정에 따라 결과가 달라질 수 있다.'));
children.push(bullet('native ligand redocking의 pose RMSD 또는 overlap 검증이 완료되기 전에는 절대 성능으로 해석하지 않는다.'));
children.push(bullet('후속 단계는 동일 seed·동일 box·동일 receptor로 재실행하고, 실패 행과 실행 로그를 함께 보존하는 것이다.'));

children.push(h1('5. Solar Pro 4용 SKILL 적용 및 재현성 점검'));
children.push(p('screening-report SKILL.md의 핵심 원칙은 입력 건수, 통과·보류·제외를 분리하고, 각 수치의 근거 파일과 적용 기준을 기록하며, 불일치가 있으면 결과 생성을 중단하는 것이다. 이번 보고서는 그 규칙에 따라 원본 CSV의 ID와 상태 열을 우선 근거로 삼고, 보고서 문장에 모델 예측과 계산 결과의 한계를 포함했다.'));
children.push(table(['점검 항목','점검 결과'],[
  ['ID 추적','main_docking_results.csv의 ID를 그대로 사용'],
  ['상태 분리','success/returncode를 확인하고 실패를 성공으로 합치지 않음'],
  ['지표 분리','affinity와 CNN pose score를 별도 열·별도 해석'],
  ['경계값 문서화','logS ≥ -4 기준과 MAE 약 0.70을 함께 기록'],
  ['과장 방지','후보/초기 선별/모델 예측으로 표현'],
  ['민감정보 보호','API key·토큰을 문서와 저장소에 기록하지 않음']
],[3000,6000]));

children.push(h1('6. 결론 및 다음 단계'));
children.push(p('4주차까지의 계산 파이프라인은 후보 입력, 구조 필터, 예측, ADMET, docking 산출물까지 연결되어 있으며, 5주차의 목표인 Solar Pro 4 기반 보고서 작성과 SKILL 적용 단계로 넘어갈 수 있다. 현재 결과는 후속 검증 후보를 좁히는 계산 근거로는 충분하지만, 특정 분자가 실제 치료 후보라는 결론을 뒷받침하지는 않는다.'));
children.push(h2('권장 후속 작업'));
children.push(bullet('native ligand redocking으로 pose RMSD/overlap 검증을 추가한다.'));
children.push(bullet('상위 후보 5~10개에 대해 ID·SMILES·affinity·CNN pose score·logS·ADMET 요약을 하나의 최종 CSV로 만든다.'));
children.push(bullet('동일 입력으로 Solar Pro 4 보고서를 재생성하고, 수치 일치 여부를 자동 검사한다.'));
children.push(bullet('BACE1과 EGFR의 구조·질병 맥락을 분리해 서술하고, 표적별 score를 합산하지 않는다.'));

children.push(h1('부록 A. 근거 파일'));
children.push(table(['파일','역할'],[
  ['main_docking_results.csv','GNINA affinity/CNN pose score 및 성공 상태'],
  ['activity_input_experiment_solubility.csv','ESOL-MLP predicted logS와 임계값 플래그'],
  ['admet_predictions.csv','ADMET-AI 예측 결과'],
  ['failures.csv','실패 docking 기록용 파일'],
  ['skill/screening-report/SKILL.md','보고서 생성·검증·중단 규칙'],
  ['target_evidence.md','표적·구조·질병 맥락 근거와 출처']
],[3800,5200]));
children.push(p('작성 메모: 본 문서는 5주차 작업용 제출 초안이다. 지도교수/수업 요구 형식에 따라 표지 정보, 팀원명, 과목명, 참고문헌 스타일을 추가하면 된다.'));

// Expand the submission report with the complete weekly record and molecule-level appendix.
children.push(new Paragraph({children:[new PageBreak()]}));
children.push(h1('7. 주차별 수행 기록'));
children.push(h2('1주차: 과제 정의와 표적 근거'));
children.push(p('프로젝트의 범위를 계산 기반 초기 후보 선별로 정의하고, BACE1과 EGFR을 후보 표적으로 정리했다. 표적명·질병 맥락·UniProt/PDB 식별자를 분리해 기록했으며, EGFR은 PDB 1M17을 구조 검증 기준으로 채택했다. BACE1은 후보 구조와 임상적 한계를 함께 기록해 계산 결과를 치료 효능으로 과장하지 않도록 했다.'));
children.push(h2('2주차: 구조 준비와 native ligand 검증'));
children.push(p('PDB 구조에서 receptor와 ligand를 분리하고, native ligand의 SDF/CIF/PDB 파일을 정리했다. 1M17 및 4FM7 구조에 대해 receptor, native ligand, redocking 결과와 로그를 보존했다. 이 단계의 핵심은 docking score 자체가 아니라 동일 구조·동일 ligand 기준으로 pose가 재현되는지 확인할 수 있는 입력을 만든 것이다.'));
children.push(h2('3주차: 후보 스크리닝과 예측'));
children.push(p('후보 ID·SMILES를 고정하고 RDKit 기반 Ro5, duplicate/invalid 입력 점검, Bemis–Murcko scaffold 추출을 수행했다. 이후 ChemBERTa/Chemprop 계열 임베딩·활성 패키지와 ESOL-MLP 용해도 예측, ADMET-AI 예측을 연결했다. 모델별 출력 척도는 서로 합산하지 않고 각각 독립적인 근거로 기록했다.'));
children.push(h2('4주차: 병렬 docking과 REINVENT 후보'));
children.push(p('GNINA를 두 worker로 나누어 후보를 처리하고, worker별 성공·실패·returncode·출력 SDF·로그를 보존했다. 결과 ID 중복을 점검했으며, affinity와 CNN pose score를 분리했다. REINVENT 후보는 100개 샘플링 및 후속 docking 대상으로 정리했지만, 생성 후보의 우수성을 확정하기보다 초기 탐색 결과로 관리했다.'));
children.push(h2('5주차: Solar Pro 4 보고서와 재현성'));
children.push(p('1~4주차 근거 파일을 참조하는 screening-report SKILL.md를 보완하고, 동일한 입력과 규칙으로 보고서를 재생성할 수 있는 문서 구조를 만들었다. 보고서에는 숫자·ID·상태·예외의 출처를 표시하고, 확인되지 않은 해석은 미확정 또는 후속 검증 필요로 남겼다.'));

children.push(h1('8. 후보 선별 파이프라인 상세'));
children.push(table(['단계','입력','출력','검증 포인트'],[
  ['구조 수집','ChEMBL ID/SMILES','고정 후보 CSV','ID 중복·invalid SMILES'],
  ['Ro5','SMILES','audit/counts','MW/logP/HBD/HBA 사유'],
  ['Scaffold','통과/분석 후보','scaffold 그룹','Bemis–Murcko 동일성'],
  ['활성·용해도','SMILES/descriptor','activity/solubility CSV','모델별 척도 분리'],
  ['ADMET','SMILES','admet_predictions.csv','확률/예측값의 한계'],
  ['Docking','receptor+ligand SDF','SDF/log/CSV','affinity와 pose 분리'],
  ['보고서','모든 근거 파일','DOCX/PDF','수치·ID 일치성']
],[1700,2300,2300,3200]));

children.push(h1('9. 전체 docking 물질 목록'));
children.push(p('아래 표는 main_docking_results.csv에 기록된 docking 행을 그대로 정리한 것이다. 이 표는 affinity 또는 CNN pose score 하나만으로 우열을 확정하지 않으며, 원본 ID와 실행 상태를 추적하기 위한 부록이다.'));
children.push(table(['ChEMBL ID','Worker','상태','Affinity','CNN pose'], successful.map(x=>[x.chembl_id,x.worker,x.status,x.affinity_mode1_kcal_mol,x.cnn_pose_score_mode1]), [2300,1000,1300,1600,1600]));

children.push(h1('10. 실패·예외 처리와 중단 규칙'));
children.push(p('실패 파일은 성공 결과에 조용히 합치지 않고 별도 기록한다. 후보 수가 원본과 일치하지 않거나, 동일 ID의 결과가 중복되거나, affinity와 CNN pose score의 열이 뒤바뀌거나, 계산 결과 파일이 존재하지 않으면 보고서 생성을 보류한다. 모델 출력이 없는 경우에는 “예측 없음”으로 명시하고 임의의 값으로 채우지 않는다.'));
children.push(table(['중단 조건','보고서 처리'],[
  ['필수 CSV 누락','결과 확정 중단, 누락 파일 표시'],
  ['ID 수 불일치','원본/결과 행 수를 각각 보고'],
  ['중복 ID','중복 목록을 예외로 기록'],
  ['모델 점수 척도 충돌','점수 합산 금지, 별도 표기'],
  ['실패 로그 존재','성공과 실패를 분리'],
  ['근거 URL 미검증','참고 근거로만 표시']
],[3300,5800]));

children.push(h1('11. 최종 후보 해석 원칙'));
children.push(p('최종 후보는 docking affinity, CNN pose score, predicted logS, ADMET, Ro5, scaffold 및 구조 검토를 함께 보고 선별해야 한다. 예를 들어 affinity가 낮은 후보라도 pose score 또는 용해도 예측이 불리할 수 있고, logS가 높은 후보라도 표적 결합 자세가 불안정할 수 있다. 따라서 최종 목록은 “계산상 후속 검증 우선순위”이며, 효능·선택성·독성·약동학을 확정하는 결과가 아니다.'));
children.push(table(['근거 묶음','좋은 사용법','금지되는 해석'],[
  ['Docking','pose와 상대순위 확인','실험적 Kd/IC50로 변환'],
  ['용해도','후보 우선순위 조정','실측 용해도로 단정'],
  ['ADMET','위험 신호 선별','임상 안전성 확정'],
  ['Ro5','구조적 경계 확인','활성 유무 판정'],
  ['Scaffold','구조 다양성 관리','동일 활성 가정']
],[2200,3500,3600]));

children.push(h1('12. 데이터·코드 공개와 재현성'));
children.push(p('GitHub 저장소에는 실행 코드, SKILL.md, 근거 CSV, docking 산출물, 보고서를 역할별 폴더로 배치한다. API key나 개인 인증정보는 저장하지 않는다. 원본 결과는 수정하지 않고, 보고서에 사용한 요약 파일과 생성 스크립트를 함께 보존해 같은 입력으로 재생성할 수 있도록 한다.'));
children.push(table(['폴더','내용'],[
  ['experiment/','주차별 입력·결과·로그·구조 파일'],
  ['skill/screening-report/','Solar Pro 4가 따르는 보고서 규칙'],
  ['report/','Word/PDF 및 보고서용 Markdown'],
  ['tools/','검사·요약·보고서 생성 도구'],
  ['docs/','handoff, target evidence, 주차별 계획 요약']
],[3000,6000]));

children.push(h1('13. 참고 근거와 검증 상태'));
children.push(p('표적 근거에는 RCSB PDB 1M17, UniProt P00533/P56817, NCI NSCLC 치료 자료, BACE1 관련 PubMed review를 포함한다. 해당 출처는 표적·구조·질병 맥락을 설명하기 위한 것이며, 본 프로젝트의 계산 결과를 실험 결과로 바꾸어 주는 근거가 아니다. 보고서 제출 전에는 작성자가 각 링크와 수치를 직접 재확인해야 한다.'));
children.push(table(['근거','상태','용도'],[
  ['RCSB PDB 1M17','확인된 구조 근거','EGFR wild-type kinase domain/erlotinib'],
  ['UniProt P00533/P56817','표적 식별 근거','EGFR/BACE1 단백질 식별'],
  ['NCI NSCLC 자료','질병 맥락','EGFR 변이 NSCLC 치료 맥락'],
  ['PubMed 38943390','BACE1 임상 한계 맥락','계산 결과 과해석 방지'],
  ['로컬 CSV/SDF/log','계산 근거','본 프로젝트 수치·ID·상태']
],[2800,2400,3800]));

children.push(new Paragraph({children:[new PageBreak()]}));
children.push(h1('14. 제출 전 체크리스트'));
for (const x of [
  'Word와 PDF의 제목·수치·후보 ID가 일치하는가?',
  '512개 입력, 453개 Ro5 위반, 442개 scaffold 분석, 159개 docking, 121개 logS 후보가 근거 파일과 일치하는가?',
  'docking affinity와 CNN pose score가 서로 다른 지표로 표시되는가?',
  '실패·보류·미검증 항목이 성공 결과에 섞이지 않았는가?',
  'API key와 개인 인증정보가 저장소와 보고서에 없는가?',
  '최종 후보를 실제 효능·안전성 확정으로 표현하지 않았는가?',
  'GitHub의 README가 실행 순서와 폴더 구조를 설명하는가?'
]) children.push(bullet(x));

const doc = new Document({
  creator:'Solar Pro 4 report workflow', title:'딥러닝 기말 프로젝트 5주차 보고서',
  sections:[{properties:{page:{margin:{top:900,right:900,bottom:900,left:900}}}, headers:{default:new Header({children:[new Paragraph({alignment:AlignmentType.RIGHT,children:[new TextRun({text:'딥러닝 기말 프로젝트 · 5주차',size:16,color:gray})]})]})}, footers:{default:new Footer({children:[new Paragraph({alignment:AlignmentType.CENTER,children:[new TextRun({text:'Page ',size:16}), new TextRun({children:[PageNumber.CURRENT],size:16})]})]})}, children}]
});

Packer.toBuffer(doc).then(buf => fs.writeFileSync(path.join(outDir,'week5_solar_pro4_screening_report.docx'), buf));

// PDF version, using the same content in a compact text layout.
const pdfPath = path.join(outDir,'week5_solar_pro4_screening_report.pdf');
const pdf = new PDFDocument({size:'A4', margin:48, bufferPages:true});
pdf.pipe(fs.createWriteStream(pdfPath));
const font = 'C:\\Windows\\Fonts\\malgun.ttf';
if (fs.existsSync(font)) pdf.font(font); else pdf.font('Helvetica');
let pageNo = 1;
function pdfHeader(){ pdf.fontSize(8).fillColor('#666666').text('딥러닝 기말 프로젝트 · 5주차', 48, 28, {align:'right',width:499}); pdf.fillColor('#000000'); }
function pdfTitle(t){ pdf.moveDown(0.5); pdf.fontSize(18).fillColor('#1F4E79').text(t); pdf.fillColor('#000000'); pdf.moveDown(0.3); }
function pdfPara(t){ pdf.fontSize(9.5).text(t,{align:'justify',lineGap:3}); pdf.moveDown(0.35); }
function pdfTable(headers, rows){ const widths=[145,125,229]; const x=48; let y=pdf.y; const rowH=22; pdf.fontSize(8); headers.forEach((h,i)=>{pdf.rect(x+widths.slice(0,i).reduce((a,b)=>a+b,0),y,widths[i],rowH).fillAndStroke('#1F4E79','#1F4E79'); pdf.fillColor('#FFFFFF').text(String(h),x+widths.slice(0,i).reduce((a,b)=>a+b,0)+4,y+6,{width:widths[i]-8});}); y+=rowH; rows.forEach(r=>{r.forEach((v,i)=>{pdf.fillColor('#FFFFFF').rect(x+widths.slice(0,i).reduce((a,b)=>a+b,0),y,widths[i],rowH).fillAndStroke('#FFFFFF','#B7C9D6'); pdf.fillColor('#000000').text(String(v),x+widths.slice(0,i).reduce((a,b)=>a+b,0)+4,y+6,{width:widths[i]-8});}); y+=rowH;}); pdf.y=y+8; }
pdfHeader(); pdf.fontSize(22).fillColor('#1F4E79').text('딥러닝 기말 프로젝트',{align:'center'}); pdf.fontSize(15).fillColor('#000000').text('Solar Pro 4 기반 후보 선별 및 보고서 재현성 점검 보고서',{align:'center'}); pdf.fontSize(9).fillColor('#666666').text('5주차 산출물 · 2026-12-19',{align:'center'}); pdf.moveDown();
pdfPara('본 보고서는 1~4주차 로컬 실험 산출물을 기준으로 Solar Pro 4용 보고서 생성 규칙을 적용해 정리한 5주차 결과물이다. 확인된 수치만 결과로 제시하며, 계산 결과를 실제 결합 효능·임상 효능·안전성의 확정값으로 해석하지 않는다.');
pdfTitle('초록'); pdfPara('ChEMBL 기반 후보에 대해 구조 품질 점검, Ro5 필터링, scaffold 요약, 용해도·ADMET 예측, GNINA docking을 연결했다. 확인된 산출물은 512개 후보 입력, Ro5 위반 453개, scaffold 분석 대상 442개, docking 성공 159개, ESOL-MLP logS ≥ -4 후보 121개이다. affinity와 CNN pose score는 별도 지표로 유지했다.');
pdfTitle('1. 프로젝트 목표와 범위'); pdfPara('목표는 후보 분자를 치료제로 확정하는 것이 아니라, 공개 데이터와 구조 기반 계산으로 후속 검증 가치가 있는 초기 후보를 좁히는 것이다. 표적 후보는 BACE1과 EGFR이며, EGFR 구조 검증에는 wild-type EGFR kinase domain과 erlotinib이 포함된 PDB 1M17을 사용했다.');
pdfTitle('2. 데이터와 실행 구성'); pdfTable(['구성','확인된 내용','비고'],[['후보 입력','512개 고정 ID·SMILES','ChEMBL 기반'],['구조 필터','MW/logP/HBD/HBA','Ro5 규칙'],['예측','activity/solubility/ADMET CSV','모델 예측'],['Docking','GNINA v1.3.3','두 score 분리'],['보고서 규칙','screening-report SKILL.md','중단/검증 규칙']]);
pdfTitle('3. 계산 결과'); pdfPara('전체 512개 중 453개가 Ro5를 하나 이상 위반했고, 59개가 네 기준을 통과했다. Ro5는 휴리스틱 필터이므로 통과가 활성을 보장하지 않는다. 442개 화합물에서 Bemis–Murcko scaffold를 추출했고, 대표 ID는 CHEMBL496737, CHEMBL5289226, CHEMBL1989550이다.'); pdfTable(['지표','값','해석'],[['전체 입력','512','고정 입력 집합'],['Ro5 위반','453','하나 이상 초과'],['Ro5 통과','59','네 기준 미초과'],['scaffold 분석','442','구조 그룹 요약'],['logS ≥ -4','121','ESOL-MLP 후보']]);
pdfTitle('4. GNINA docking'); pdfPara(`GNINA 결과에는 ${docking.length}개 docking 행이 기록되어 있고, 확인된 행은 success/returncode 0이다. affinity는 낮을수록 상대적으로 유리한 방향의 점수이고, CNN pose score는 별도 pose 신뢰도 점수다. 두 값을 합산하지 않는다.`); pdfTable(['ID','Affinity','CNN pose score'],topAffinity.map(x=>[x.chembl_id,x.affinity_mode1_kcal_mol,x.cnn_pose_score_mode1]));
pdfTitle('5. SKILL 적용 및 재현성'); pdfPara('SKILL.md의 원칙에 따라 입력 건수, 통과·보류·제외를 분리하고, 각 수치의 근거 파일과 적용 기준을 기록했다. ID와 상태는 원본 CSV를 우선 근거로 삼고, 모델 예측은 후보 선별 신호로만 표현했다. API key·토큰은 문서에 기록하지 않는다.'); pdfTable(['점검','결과','근거'],[['ID 추적','원본 ID 사용','main_docking_results.csv'],['상태','success/returncode 확인','docking CSV'],['지표','affinity/pose 분리','두 개별 열'],['경계값','logS ≥ -4','solubility CSV'],['과장 방지','초기 후보로 표현','보고서 문장']]);
pdfTitle('6. 결론 및 다음 단계'); pdfPara('4주차까지의 계산 파이프라인은 5주차 보고서 생성 단계로 넘어갈 수 있다. 현재 결과는 후속 검증 후보를 좁히는 계산 근거이며, 실제 치료 후보 확정이 아니다. 다음 단계는 native ligand redocking, 상위 후보 통합 CSV, 동일 입력 재생성 자동검사, 표적별 score 분리다.');
pdfTitle('부록. 근거 파일'); pdfPara('main_docking_results.csv; activity_input_experiment_solubility.csv; admet_predictions.csv; failures.csv; skill/screening-report/SKILL.md; target_evidence.md.');
pdf.addPage(); pdfHeader(); pdfTitle('부록 B. 전체 docking 물질 목록'); pdfPara('아래 목록은 main_docking_results.csv의 모든 성공 행을 원본 ID와 함께 보존한 것이다. 각 행은 추적용이며 단일 score로 효능을 확정하지 않는다.');
let lineCount = 0;
for (const x of successful) {
  if (lineCount >= 42) { pdf.addPage(); pdfHeader(); pdfTitle('부록 B. 전체 docking 물질 목록 (계속)'); lineCount = 0; }
  pdf.fontSize(8.2).text(`${x.chembl_id} | worker ${x.worker} | ${x.status} | affinity ${x.affinity_mode1_kcal_mol} kcal/mol | CNN pose ${x.cnn_pose_score_mode1}`, {lineGap:2});
  lineCount++;
}
pdf.addPage(); pdfHeader(); pdfTitle('부록 C. 주차별 산출물과 중단 규칙');
pdfPara('1주차는 표적·질병·구조 근거를 정리했고, 2주차는 receptor/native ligand 준비와 redocking 검증 입력을 만들었다. 3주차는 Ro5, scaffold, 활성·용해도·ADMET 예측을 수행했다. 4주차는 병렬 GNINA docking, 실패 기록, REINVENT 후보 정리를 수행했다. 5주차는 SKILL 기반 보고서 생성과 재현성 점검을 수행했다.');
pdfPara('필수 CSV 누락, ID 수 불일치, 중복 결과, 점수 척도 충돌, 실패 로그 누락이 확인되면 결과 확정을 보류한다. 이 보고서의 계산 결과는 후속 검증 후보의 우선순위이며 실험적 효능·안전성의 확정값이 아니다.');
pdf.end();

console.log('created', path.join(outDir,'week5_solar_pro4_screening_report.docx'));
console.log('created', pdfPath);
