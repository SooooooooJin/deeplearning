#!/usr/bin/env python
"""보고서에 그림이 실제로 삽입됐는지 확인한다. 표준 라이브러리만 사용한다.

캡션만 쓰고 이미지 삽입 문법(`![캡션](figures/파일.png){width=14}`)을 빠뜨리는 일이 있었다.
그러면 docx 에 글자만 남고 그림이 사라지는데, 수치 검사로는 잡히지 않는다.

검사하는 것
- `report/figures/` 의 png 가 모두 보고서에 삽입됐는지.
- 삽입된 경로가 실제로 있는 파일인지.
- "그림 N." 캡션 수와 삽입된 이미지 수가 같은지. 캡션만 있고 그림이 없으면 걸린다.

사용: python check_figures.py --report report/report.md --figures report/figures
"""
import argparse
import re
import sys
from pathlib import Path

IMAGE = re.compile(r"!\[[^\]]*\]\(([^)]+?\.(?:png|jpe?g|gif|svg))\)")
CAPTION = re.compile(r"^그림\s*(\d+)\s*[.:]")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--report", required=True, type=Path)
    ap.add_argument("--figures", required=True, type=Path)
    args = ap.parse_args()

    if not args.report.is_file():
        print("보고서를 찾지 못했다: %s" % args.report)
        sys.exit(2)
    if not args.figures.is_dir():
        print("그림 폴더를 찾지 못했다: %s" % args.figures)
        sys.exit(2)

    text = args.report.read_text(encoding="utf-8")
    base = args.report.parent

    inserted = IMAGE.findall(text)
    captions = [m.group(1) for line in text.splitlines()
                if (m := CAPTION.match(line.strip()))]

    on_disk = sorted(p.name for p in args.figures.glob("*.png"))
    used = {Path(p).name for p in inserted}

    missing_file = [p for p in inserted if not (base / p).is_file()]
    not_used = [n for n in on_disk if n not in used]

    print("그림 폴더의 파일 %d개, 보고서에 삽입된 그림 %d개, 캡션 %d개"
          % (len(on_disk), len(inserted), len(captions)))

    bad = False
    if not_used:
        bad = True
        print("보고서에 넣지 않은 그림 %d개" % len(not_used))
        for n in not_used:
            print("  %s" % n)
    if missing_file:
        bad = True
        print("가리키는 파일이 없는 삽입 %d개" % len(missing_file))
        for p in missing_file:
            print("  %s" % p)
    if len(captions) != len(inserted):
        bad = True
        print("캡션 %d개와 삽입된 그림 %d개가 맞지 않는다. 캡션만 쓰고 "
              "![캡션](figures/파일.png){width=14} 를 빠뜨리지 않았는지 본다."
              % (len(captions), len(inserted)))

    if not bad:
        print("그림 검사 통과")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
