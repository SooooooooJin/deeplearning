#!/usr/bin/env python
"""보고서의 수치가 results/<이름>/ 의 파일에 있는 값인지 확인한다(근거 없는 수치 검출). 표준 라이브러리만 사용한다.

- 소수(예: 0.8881, 56.46)는 소수 자릿수에 맞춰 반올림한 값이 results 의 어느 수치와 같아야 한다.
- 두 자리 이상 정수(예: 142, 577)는 results 에 같은 정수가 있어야 한다. 연도(19xx, 20xx)와 URL 안의 숫자는 건너뛴다.
- 참고문헌 절(`## 참고문헌` 부터 다음 제목까지)의 수치는 건너뛴다. 권·호·쪽수·arXiv 번호는 연구 결과가 아니라
  서지 정보이고 results 에 있을 수 없다. 서지 정보가 맞는지는 이 검사가 아니라 출처를 직접 확인해서 가린다.
- 본문에서 참고문헌을 가리키는 번호(`[11]`, `[1, 5]`)도 수치가 아니므로 건너뛴다.
- 찾지 못한 수치는 줄 번호와 함께 출력하고 종료 코드 1 로 끝낸다. 이 경우 보고서가 아니라 results 에서 값을 다시 가져온다.
- 눈에 보이지 않는 문자(줄바꿈 없는 하이픈, 비분리 공백, 폭 없는 공백 등)도 함께 검출한다. 화면으로는
  보이지 않지만 이름 대조와 문자열 검색을 깨뜨리므로 보통 하이픈과 보통 공백으로 바꾼다.

사용: python check_numbers.py --report report/report.md --dir results/propranolol
     python check_numbers.py --report report/report.md --dir results/imatinib results/paclitaxel

`--dir` 에는 폴더를 여러 개 줄 수 있다. 보고서가 메인 물질 말고 비교 사례의 수치도 쓰면, 그 물질의
폴더를 모두 넣어야 한다. 넣지 않으면 근거가 있는 수치가 "근거를 찾지 못한 수치" 로 잡힌다.
"""
import argparse
import re
import sys
from pathlib import Path

DECIMAL = re.compile(r"(?<![\w.])[-−–]?(\d+\.\d+)(?![\w.])")
INTEGER = re.compile(r"(?<![\w.-])(\d{2,})(?![\w.])")
VERSION = re.compile(r"\d+\.\d+\.\d+")
URL = re.compile(r"https?://\S+")
CITATION = re.compile(r"\[\d+(?:\s*[,–-]\s*\d+)*\]")
HEADING_ANY = re.compile(r"^#{1,6}\s")
REF_HEADING = re.compile(r"^#{1,6}\s*참고문헌\s*$")

# 보통 문자처럼 보이지만 다른 문자. 생성 모델이 섞어 넣으면 이름 대조가 조용히 실패한다.
LOOKALIKE = {
    " ": "비분리 공백 → 보통 공백",
    " ": "좁은 비분리 공백 → 보통 공백",
    "­": "소프트 하이픈 → 삭제",
    "‑": "줄바꿈 없는 하이픈 → 보통 하이픈 -",
    "​": "폭 없는 공백 → 삭제",
    "‌": "폭 없는 비결합자 → 삭제",
    "‍": "폭 없는 결합자 → 삭제",
    "⁠": "단어 결합자 → 삭제",
    "﻿": "바이트 순서 표시 → 삭제",
}


# 본문에 나오면 안 되는 표현. 부록과 용어집은 검사하지 않는다(재현 방법은 예외).
STYLE = [
    (re.compile(r"(라고|다고)\s*쓰지\s*않는다|쓰지\s*않고,?\s|라고\s*쓴다|로\s*쓴다"),
     "지시문 말투. 지시는 따르되 옮겨 적지 않고 사실만 쓴다"),
    (re.compile(r"추정하지\s*않는다|기재한다|만\s*확인하며"),
     "지시문 말투. 무엇을 썼는지가 아니라 사실을 쓴다"),
    (re.compile(r"그림\s*\d+\s*(은|는)\s|그림\s*\d+\s*참조|표\s*\d+\s*에\s*정리한다|표와\s*같이"),
     "그림·표를 가리키는 문장. 해석을 바로 쓴다"),
    (re.compile(r"names\.json|summary\.json|report_notes|tables/|input\.json|step_notes"),
     "결과 폴더의 파일 이름. 본문에 쓰지 않는다"),
    (re.compile(r"처음\s*나올\s*때|이유와\s*함께\s*적"),
     "규칙을 지켰다는 서술. 규칙은 지키되 언급하지 않는다"),
    # 아래는 SKILL 의 지시문이 그대로 옮겨진 적이 있는 표현이다. 사실 서술에는
    # 쓰이지 않는 현재형 금지문만 골라 넣는다. "겹치지 않는다" 같은 관측 서술은
    # 걸리지 않아야 하므로 일반적인 "~지 않는다" 는 넣지 않는다.
    (re.compile(r"같은\s*문단에\s*섞지\s*않는다|섞어\s*쓰지\s*않는다|혼동하지\s*않는다"),
     "지시문 말투. 무엇을 섞지 말라는 것은 작성 지시이지 보고 내용이 아니다"),
    # "더하거나 한쪽을" 은 낱말만으로는 지시문이 아니다. 과거형으로 고친 뒤에도
    # 계속 걸려 같은 문장을 두 번 고치게 만들었다(2026-12-21). 어미로만 판단한다.
    (re.compile(r"합산하지\s*않는다|환산하지\s*않는다|만들지\s*않는다"),
     "지시문 말투. 하지 않은 일은 과거형 사실로 쓴다"),
    (re.compile(r"옮겨\s*적지\s*않는다|지어내지\s*않는다|채우지\s*않는다|쓰지\s*말고|넣지\s*않는다"),
     "지시문 말투. 지시는 따르되 보고서에는 사실만 쓴다"),
    # 아래는 2026-12-20 사용자 검토에서 지적된 낱말이다.
    (re.compile(r"사후"), "요즘 잘 쓰지 않는 말. '도킹 뒤', '도킹을 마친 뒤'로 쓴다"),
    (re.compile(r"지배돼"), "어색한 줄임. '비지배 집합에 남지 않은'으로 쓴다"),
    (re.compile(r"수업"), "이것은 과제다. '실습 자료', '실습 견본 재현'으로 쓴다"),
    (re.compile(r"\d\s*(개|종|회)?\s*이하"), "부등호로 쓴다. '500 이하' 대신 '≤ 500'"),
    # "한 번만 했다"(분할 횟수)처럼 횟수를 세는 말 뒤의 '만'은 한계 서술이므로 뺀다.
    (re.compile(r"(?<![번례])만\s*(했다|확인했다|돌렸다|썼다)"),
     "성과를 깎는 조사. 한 일은 한 일 그대로 적고 한계는 4장에서 밝힌다"),
    (re.compile(r"규칙은\s*실행\s*전에\s*정했다"),
     "작업 순서에 대한 서술. 규칙의 내용만 쓴다"),
    # SKILL 이 "어느 절에 무엇을 쓴다" 고 적어 둔 배치 지시가 본문에 그대로 옮겨진
    # 적이 있다(2026-12-21, "deepchem 미설치는 2.3의 제약 열과 4장에 쓴다").
    # 그 지시대로 쓰되 지시 문장 자체를 옮기면 안 된다.
    (re.compile(r"(절|장|열|표|그림)\s*에?\s*(쓴다|적는다|넣는다|남긴다)"),
     "어느 자리에 무엇을 쓰라는 배치 지시. 지시대로 쓰되 문장은 옮기지 않는다"),
]
APPENDIX = re.compile(r"^#{1,3}\s*(부록|용어집|작성 정보)")


def style_issues(text):
    """(줄 번호, 걸린 표현, 이유, 줄 내용) 목록. 부록부터는 검사하지 않는다."""
    found = []
    for no, line in enumerate(text.splitlines(), 1):
        if APPENDIX.match(line):
            break
        for rx, why in STYLE:
            m = rx.search(line)
            if m:
                found.append((no, m.group(0).strip(), why, line.strip()))
    return found


def lookalikes(text):
    """(줄 번호, 문자 이름, 바꿀 값, 줄 내용) 목록을 돌려준다."""
    found = []
    for no, line in enumerate(text.splitlines(), 1):
        for ch in sorted(set(line) & set(LOOKALIKE)):
            found.append((no, "U+%04X" % ord(ch), LOOKALIKE[ch], line.strip()))
    return found


HEADING = re.compile(r"^(#{1,6})\s+\d+(\.\d+)*\.?\s")


GROUPED = re.compile(r"(?<=\d),(?=\d{3}(?!\d))")


def clean(line):
    # 제목의 절 번호(### 6.2 …)는 근거가 필요한 수치가 아니다.
    line = HEADING.sub(r"\1 ", line)
    # 천 단위 쉼표(2,897,819)는 결과 파일에 쉼표 없이 저장돼 있다.
    line = GROUPED.sub("", line)
    line = URL.sub(" ", line)
    # 참고문헌을 가리키는 번호([11], [1, 5], [9–11])는 수치가 아니다.
    line = CITATION.sub(" ", line)
    line = VERSION.sub(" ", line)
    return re.sub(r"\([^)\s]*\.(?:png|jpe?g|svg|gif)\)(\{width=[\d.]+\})?", " ", line)


def source_numbers(root):
    decimals, integers = [], set()
    for path in Path(root).rglob("*"):
        if path.suffix.lower() not in {".json", ".csv", ".md", ".txt"} or not path.is_file():
            continue
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        text = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text)
        decimals += [float(x) for x in re.findall(r"\d+\.\d+", text)]
        integers |= set(re.findall(r"(?<![\w.])\d+(?![\w.])", text))

    # ASKCOS 온도는 켈빈으로만 저장된다. 보고서는 °C 로 쓰므로 환산값도 근거로 인정한다.
    # 온도로 볼 수 있는 범위(200~600 K)만 환산해 검사가 느슨해지지 않게 한다.
    kelvin = [v for v in decimals if 200.0 <= v <= 600.0]
    kelvin += [float(v) for v in integers if v.isdigit() and 200 <= int(v) <= 600]
    celsius = [v - 273.15 for v in kelvin]
    decimals += celsius
    integers |= {str(int(round(c))) for c in celsius if c >= 0}
    return decimals, integers


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--report", required=True, type=Path)
    ap.add_argument("--dir", required=True, type=Path, nargs="+",
                    help="근거로 삼을 결과 폴더. 여러 개를 줄 수 있다")
    ap.add_argument("--no-integers", action="store_true", help="정수는 확인하지 않는다")
    args = ap.parse_args()

    report_text = args.report.read_text(encoding="utf-8")
    missing = [d for d in args.dir if not d.is_dir()]
    if missing:
        print("폴더를 찾지 못했다: %s" % ", ".join(str(d) for d in missing))
        sys.exit(2)
    decimals, integers = [], set()
    for folder in args.dir:
        found_decimals, found_integers = source_numbers(folder)
        decimals += found_decimals
        integers |= found_integers
    rounded = {}
    bad, checked = [], 0
    in_references = False
    for no, raw in enumerate(report_text.splitlines(), 1):
        # 참고문헌의 권·호·쪽수·arXiv 번호는 서지 정보라 results 에 있을 수 없다.
        if REF_HEADING.match(raw):
            in_references = True
            continue
        if in_references and HEADING_ANY.match(raw):
            in_references = False
        if in_references:
            continue
        line = clean(raw)
        for m in DECIMAL.finditer(line):
            token = m.group(1)
            places = len(token.split(".")[1])
            table = rounded.setdefault(places, {round(v, places) for v in decimals})
            checked += 1
            if round(float(token), places) not in table:
                bad.append((no, token, raw.strip()))
        if not args.no_integers:
            for m in INTEGER.finditer(DECIMAL.sub(" ", line)):
                token = m.group(1)
                if re.fullmatch(r"(19|20)\d\d", token):
                    continue
                checked += 1
                if token not in integers:
                    bad.append((no, token, raw.strip()))
    odd = lookalikes(report_text)
    style = style_issues(report_text)
    print("확인한 수치 %d개, 근거를 찾지 못한 수치 %d개" % (checked, len(bad)))
    for no, token, text in bad:
        print("  %d줄  %s  ← %s" % (no, token, text[:90]))
    print("보이지 않는 문자 %d개" % len(odd))
    for no, code, fix in sorted({(n, c, f) for n, c, f, _ in odd}):
        print("  %d줄  %s  %s" % (no, code, fix))
    print("문체 규칙 위반 %d개" % len(style))
    for no, hit, why, text in style:
        print("  %d줄  \"%s\"  %s" % (no, hit, why))
        print("        ← %s" % text[:100])
    sys.exit(1 if bad or odd or style else 0)


if __name__ == "__main__":
    main()
