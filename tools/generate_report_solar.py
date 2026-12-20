#!/usr/bin/env python
"""SKILL.md 를 근거로 Solar Pro 4 에게 보고서를 쓰게 한다. Upstage API 를 직접 부른다.

OpenCode 로 돌리면 `max_tokens` 가 32000 으로 고정돼 추론 토큰과 답변이 그 한도를
나눠 쓴다. 추론 수준을 max 로 두면 본문이 3.2 절쯤에서 잘린다(2026-12-21 확인).
Upstage API 를 직접 부르면 출력 한도를 131072 까지 올릴 수 있어 한 번에 끝난다.

대신 모델이 검사 스크립트를 직접 돌리지 못하므로, 검사와 docx 변환은 이 스크립트를
부른 쪽에서 하고 위반이 나오면 `--fix` 로 그 내용을 모델에 돌려준다.

키는 환경변수 `UPSTAGE_API_KEY` 에서 읽는다. 파일이나 인자로 넘기지 않는다.

사용:
  python tools/generate_report_solar.py --out report/report_solar.md
  python tools/generate_report_solar.py --out report/report_solar.md --fix 검사결과.txt
"""
import argparse
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "screening-report" / "SKILL.md"
URL = "https://api.upstage.ai/v1/chat/completions"
MODEL = "solar-pro4"
MAX_TOKENS = 131072
REASONING = "max"

TASK = """너는 위 규칙 파일(SKILL.md)을 따라 딥러닝 기말 프로젝트 보고서를 쓴다.

- 출력은 보고서 마크다운 **본문만** 낸다. 인사말, 설명, ```markdown 같은 코드펜스를 붙이지 않는다.
- 규칙 파일의 "보고서 구성" 표에 있는 장을 하나도 빠뜨리지 않는다: 제목, 부제목,
  초록, 1. 서론, 2. 연구 방법(2.1~2.5), 3. 결과(3.1~3.7), 4. 고찰, 5. 결론,
  참고문헌, 부록(재현 방법). **용어집은 넣지 않는다.**
- 제목 바로 아래 부제목은 `*AI신약학과 전수진*` (별표 하나) 형식이다.
- **제목 한 줄은 규칙 파일의 "제목" 절에 적힌 문장을 글자 그대로 쓴다.** 새로 짓지 않는다.
- **참고문헌은 규칙 파일의 "참고문헌" 절에 있는 열 줄을 글자 그대로, 그 순서로 쓴다.**
  항목을 빼거나 합치지 않고, URL 을 지우고 설명으로 바꾸지 않는다. 뒤에 개수를 세는
  문장을 붙이지 않는다.
- **2장과 3장의 절 이름은 규칙 파일 "보고서 구성" 표의 이름을 글자 그대로 쓴다.**
  순서도 표와 같게 한다. 절 이름을 풀어 쓰거나 바꾸지 않는다.
- 수치는 규칙 파일의 "확인된 수치" 절에 있는 값만 쓴다. 거기에 없는 값은 지어내지 않는다.
- 그림 아홉 장을 규칙 파일의 "그림" 표에 적힌 자리에 모두 넣는다. 각 그림은 세 덩어리다:
  `![그림 N. 제목](figures/<파일명>){width=14}` 줄, 빈 줄, `그림 N. 제목` 캡션 줄,
  빈 줄, 그 그림에서 읽히는 것 2~3문장. 캡션 글자는 대괄호 안과 똑같이 적는다.
- 표 아홉 개에 모두 번호와 제목을 붙인다. 표 바로 위에 `표 N. 제목` 한 줄을 둔다.
  번호는 규칙 파일의 표 목록을 따른다.
- 4장에는 규칙 파일의 "4장(고찰)에 들어갈 근거" 표의 항목을 하나도 빠뜨리지 않는다.
- 규칙 파일의 문장을 그대로 옮기지 않는다. 규칙 파일에는 "~라고 쓰지 않는다" 같은
  작성 지시가 들어 있다. 지시는 따르되 보고서에는 사실만 평서문으로 쓴다.
- 금지 낱말: `사후`(→ `도킹 뒤`), `수업`(→ `실습 자료`/`실습 견본 재현`),
  `지배돼`(→ `비지배 집합에 남지 않은`), 숫자 뒤의 `이하`(→ `≤`),
  한 일을 깎는 `~만 했다`, "규칙은 실행 전에 정했다" 류의 작업 순서 서술.
- 본 도킹 159행 전체 목록은 넣지 않는다. 부록은 재현 방법 하나뿐이고 용어집은 없다.
- 3.6과 3.7의 구조 서술은 규칙 파일의 "최종 후보와 생성 후보의 구조 특징" 절에 있는
  센 값으로 쓴다. "구조가 다양하다", "한 계열로 설명되지 않는다" 같은 말로 끝내지 않는다.
  어떤 조각이 몇 개 후보에 나타나는지, 두 집합이 어디서 갈리는지를 적는다.
- 참고문헌과 부록을 뺀 본문은 20쪽이 상한이고 12쪽 안팎을 목표로 한다.

이제 보고서 전체를 처음부터 끝까지 한 번에 써라."""

FIX = """위 보고서에 대해 검사 스크립트가 아래 결과를 냈다.

{report_body}

--- 검사 결과 ---
{issues}
--- 검사 결과 끝 ---

걸린 곳을 고쳐 보고서 **전체**를 다시 낸다. 걸리지 않은 부분은 그대로 둔다.
출력은 보고서 마크다운 본문만 낸다. 코드펜스를 붙이지 않는다."""


def call(messages, log):
    key = os.environ.get("UPSTAGE_API_KEY")
    if not key:
        sys.exit("UPSTAGE_API_KEY 가 없다. setx UPSTAGE_API_KEY \"<키>\" 로 넣고 터미널을 새로 연다.")
    body = json.dumps({
        "model": MODEL,
        "reasoning_effort": REASONING,
        "max_tokens": MAX_TOKENS,
        "stream": True,
        "messages": messages,
    }).encode("utf-8")
    req = urllib.request.Request(URL, data=body, headers={
        "Authorization": "Bearer %s" % key,
        "Content-Type": "application/json",
    })
    out, finish, started, last = [], None, time.time(), time.time()
    with urllib.request.urlopen(req, timeout=3600) as resp:
        for raw in resp:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            payload = line[5:].strip()
            if payload == "[DONE]":
                break
            try:
                chunk = json.loads(payload)
            except json.JSONDecodeError:
                continue
            for ch in chunk.get("choices", []):
                piece = (ch.get("delta") or {}).get("content")
                if piece:
                    out.append(piece)
                if ch.get("finish_reason"):
                    finish = ch["finish_reason"]
            if time.time() - last > 30:
                last = time.time()
                log("  ... %d자, %d초 경과" % (sum(len(p) for p in out), time.time() - started))
    return "".join(out), finish, time.time() - started


def strip_fence(text):
    t = text.strip()
    if t.startswith("```"):
        t = t.split("\n", 1)[1] if "\n" in t else t
        if t.rstrip().endswith("```"):
            t = t.rstrip()[:-3]
    return t.strip() + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--fix", type=Path, help="검사 결과 파일. 주면 기존 보고서를 고친다")
    args = ap.parse_args()

    def log(msg):
        print(msg, flush=True)

    rules = SKILL.read_text(encoding="utf-8")
    if args.fix:
        body = args.out.read_text(encoding="utf-8")
        issues = args.fix.read_text(encoding="utf-8")
        user = rules + "\n\n---\n\n" + FIX.format(report_body=body, issues=issues)
        log("고치는 중 (검사 결과 %d자)" % len(issues))
    else:
        user = rules + "\n\n---\n\n" + TASK
        log("생성 중 (규칙 %d자)" % len(rules))

    text, finish, secs = call([{"role": "user", "content": user}], log)
    log("끝: %d자, finish_reason=%s, %.0f초" % (len(text), finish, secs))
    if finish == "length":
        log("경고: 출력 한도에 걸려 잘렸다. 보고서가 끝까지 나오지 않았다.")
    if not text.strip():
        sys.exit("빈 응답이다. 저장하지 않는다.")
    args.out.write_text(strip_fence(text), encoding="utf-8")
    log("저장: %s" % args.out)


if __name__ == "__main__":
    main()
