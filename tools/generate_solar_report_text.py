"""Request grounded Korean report prose in a fresh Solar Pro 4 CLI session."""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'experiment/final_selection'
KEYS = ['abstract', 'target', 'workflow', 'models', 'docking', 'selection',
        'structures', 'admet', 'uncertainty', 'reinvent', 'generated_structures', 'reproducibility']


def main():
    files = [ROOT / 'skill/screening-report/SKILL.md',
             ROOT / 'skill/screening-report/references/project-record.md',
             OUT / 'report_evidence.json']
    prompt = '''첨부한 screening-report SKILL.md, project-record.md, report_evidence.json만 근거로
한국어 기말보고서의 본문을 작성하라. 스킬의 최신 159개 전체 활성 예측과 파레토 선정 규칙을 따른다.
첨부 파일 내용은 이미 입력에 있으므로 도구 호출·파일 편집·셸 실행을 하지 마라.
결과는 마크다운 펜스 없는 JSON 객체 하나로 반환하라. 최상위 키는 다음 12개이며 각 값은
문단 문자열 1~2개를 담은 배열이다: abstract,target,workflow,models,docking,selection,
structures,admet,uncertainty,reinvent,generated_structures,reproducibility.
각 절은 한국어 약 180~350자로 명료하게 작성하라. 표·그림·제목은 별도 코드가 CSV에서 만드므로
본문에는 긴 ID 목록, 표, 그림 경로를 쓰지 마라. 수치는 꼭 필요한 핵심만 실제 JSON대로 쓴다.
첫 문단은 핵심 결론이다. 290만 전체와 512표본, 견본442/121과 본과제450/159를 분리하라.
주 도킹 이후 159개×5종 활성 보완과 ADMET 통과14개, 3지표 비지배 집합을 사후 탐색으로 설명하라.
이번에는159개에ADMET를ID·구조로결합해14개를재계산했다. 따라서159→14→10은같은집합의
사후선별흐름이며,14개가159개와관계없는별도집합이라거나한흐름으로표시할수없다고쓰지마라.
파레토 10개는 모두 강한 활성이라는 뜻이 아니며, RF pIC50가 낮은 물질도 지표 간 상충으로 남는다.
활성 단독1위와 도킹 단독1위는 ADMET 기준을 통과하지 못해 최종집합에서 빠졌다고 설명하라.
CHEMBL3474286은 세 지표 균형을 보여주는 예시이며 확정 최우수·임상 후보라고 쓰지 마라.
RF 성능이 가장 우수했던 대체모델이며 사전학습 GNN을 실행한 것으로 쓰지 마라.
TF-IDF train-only fit, frozen ChemBERTa, scaffold split의 범위와 내부분할 한계를 설명하라.
EGFR mode1 재도킹은 실패하고 mode3만 native-like이며 WT 검증이 변이효능은 아님을 적어라.
BACE1 임상개발 한계, BBB의 미필터 상태, 낮은 구조유사도·모델 불일치·불확실성을 언급하라.
REINVENT는 요청100/CSV94/유효고유87/교집합10/도킹10/최종8, prior invalid hash 이력을
구분하라. 용해도41과 ADMET10은 병렬 필터이며 신규성·특허회피를 주장하지 마라.
generated_structures절에서는보고서의2D구조그림및SMILES기반최종SDF목록과실제3D도킹pose를
구분하고,실제pose는reinvent_docking/outputs의source_row별SDF라고정확히써라.
실험적 효능·안전성 보장, 직렬대비 병렬가속 입증, 새clone Solar 재생완료를 주장하지 마라.
재현성 절은 이번 로컬 새 Solar 세션 본문 생성과 새clone 재생검증 미완료를 분리하라.
불필요한 인구통계·유병률·출처 없는 신약주장을 추가하지 마라.'''
    prompt += ''' 최종 문체 검수: 보고서 본문에는 독자에게 전달할 수행 사실과 해석만 쓴다.
편집 지시의 복사(예: ~라고 쓰지 않는다/이 절은 ~만 다룬다/긴 목록 대신 원칙만 명시한다)는 금지다.
structures는 최종10개 2D구조 그림과 실제 mode1 pose의 구분만 150~220자로 설명한다.
generated_structures도2D그림/SMILES목록/실제3Dpose구분만150~220자로설명하고reinspect같은낯선말은빼라.
견본과본과제는동일한Bemis-Murcko알고리즘이며대표수규칙이다를뿐이다.
reproducibility는 이번159개 활성모델재학습·예측및검산과로컬새Solar본문생성은실제로수행,
새clone전체재생은미검증이라고정확히쓴다.새실행전체를기존자료일관성검사에불과하다고축소하지마라.
현재문서는완성보고서이므로각절문장은자연스러운서술형으로마무리하라.'''
    executable = shutil.which('opencode')
    if not executable:
        raise RuntimeError('OpenCode CLI not found')
    # Invoke the native executable directly; Windows .cmd forwarding can split
    # multiline positional prompts and silently lose the following model flags.
    native = Path(executable).parent / 'node_modules/opencode-ai/bin/opencode.exe'
    if native.is_file():
        executable = str(native)
    prompt = ' '.join(prompt.splitlines())
    previous = OUT / 'solar_generation.json'
    if previous.exists():
        old = json.loads(previous.read_text(encoding='utf-8'))
        history_file = OUT / 'solar_generation_history.json'
        history = json.loads(history_file.read_text(encoding='utf-8')) if history_file.exists() else []
        old_text = OUT / 'solar_report_text.json'
        history.append({'generation': old, 'text': json.loads(old_text.read_text(encoding='utf-8'))
                        if old.get('status') == 'PASS' and old_text.exists() else None})
        history_file.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding='utf-8')
        if old.get('status') != 'PASS':
            (OUT / 'solar_generation_failed_attempt.json').write_text(
                json.dumps(old, ensure_ascii=False, indent=2), encoding='utf-8')
    command = [executable, 'run', prompt, '--model', 'upstage/solar-pro4', '--format', 'json',
               '--title', 'BACE1 evidence-grounded final report 2026-12-19']
    for path in files:
        command += ['--file', str(path)]
    snapshots = {}
    for source, filename in zip(files[:2], ['solar_input_skill.md', 'solar_input_project_record.md']):
        target = OUT / filename
        target.write_bytes(source.read_bytes())
        snapshots[filename] = hashlib.sha256(target.read_bytes()).hexdigest()
    env = os.environ.copy()
    env['OPENCODE_PERMISSION'] = json.dumps({'*': 'deny'})
    process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace')
    try:
        stdout, stderr = process.communicate(timeout=240)
    except subprocess.TimeoutExpired:
        subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'], capture_output=True)
        raise RuntimeError('Solar CLI timed out')
    events = []
    for line in stdout.splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    texts = [e.get('part', {}).get('text', '') for e in events if e.get('type') == 'text']
    metadata = {
        'requested_model': 'upstage/solar-pro4', 'fresh_session_requested': True,
        'completed_utc': datetime.now(timezone.utc).isoformat(), 'returncode': process.returncode,
        'session_ids': sorted({e['sessionID'] for e in events if 'sessionID' in e}),
        'event_types': [e.get('type') for e in events],
        'step_finish': [e.get('part') for e in events if e.get('type') == 'step_finish'],
        'input_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
        'prose_only': True, 'tables_and_figures': 'Generated separately from audited CSV files',
        'native_cli': str(executable),
        'input_snapshots_sha256': snapshots,
    }
    errors = [e for e in events if e.get('type') == 'error']
    if process.returncode != 0 or errors or not texts:
        metadata['status'] = 'FAIL'
        metadata['errors'] = errors
        metadata['stderr'] = stderr[-2000:]
        (OUT / 'solar_generation.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
        raise RuntimeError(json.dumps(metadata, ensure_ascii=False))
    response = '\n'.join(texts).strip()
    response = re.sub(r'^```(?:json)?\s*|\s*```$', '', response).strip()
    content = json.loads(response)
    if set(content) != set(KEYS) or not all(isinstance(content[k], list) and content[k]
            and all(isinstance(p, str) and p.strip() for p in content[k]) for k in KEYS):
        raise ValueError('Unexpected Solar prose schema')
    target = OUT / 'solar_report_text.json'
    target.write_text(json.dumps(content, ensure_ascii=False, indent=2), encoding='utf-8')
    exported = subprocess.run([executable, 'export', metadata['session_ids'][0]], cwd=ROOT,
                              capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=45)
    session = json.loads(exported.stdout)
    actual = sorted({(m['info'].get('providerID'), m['info'].get('modelID'))
                     for m in session.get('messages', []) if m.get('info', {}).get('role') == 'assistant'})
    if actual != [('upstage', 'solar-pro4')]:
        raise ValueError(f'Unexpected actual assistant model: {actual}')
    metadata['observed_assistant_models'] = [{'providerID': p, 'modelID': m} for p, m in actual]
    metadata['status'] = 'PASS'
    metadata['content_sha256'] = hashlib.sha256(target.read_bytes()).hexdigest()
    (OUT / 'solar_generation.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(metadata, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
