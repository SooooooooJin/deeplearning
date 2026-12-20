#!/usr/bin/env python
"""report.md(마크다운 일부)를 report.docx 로 바꾼다. python-docx 가 필요하다: pip install python-docx

지원하는 문법
  # 제목        ## 절        ### 소절
  문단(빈 줄로 구분)        - 목록        1. 번호 목록
  | 파이프 | 표 |           ![그림 캡션](경로){width=12}     (width 는 cm, 생략하면 15)
  **굵게**   `코드`         <!-- pagebreak -->

사용: python md_to_docx.py report/report.md report/report.docx
이미지 경로는 report.md 가 있는 폴더를 기준으로 읽는다.
"""
import re
import struct
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "맑은 고딕"
# 그림이 이 높이를 넘으면 너비를 줄여 맞춘다. 키 큰 그림은 남은 자리에 못 들어가
# 통째로 다음 쪽으로 밀리고, 그만큼 앞쪽에 빈 자리가 남는다.
MAX_IMAGE_H_CM = 8.2
# 행이 이보다 많은 표는 쪽을 넘겨 이어 쓴다. 통째로 넘기면 앞쪽이 비어 버린다.
TABLE_SPLIT_ROWS = 7
TEAL = RGBColor(0x00, 0x6D, 0x70)
NAVY = RGBColor(0x16, 0x2B, 0x48)
GRAY = RGBColor(0x47, 0x59, 0x6B)


def set_font(style_or_run, name=FONT):
    style_or_run.font.name = name
    rpr = style_or_run.element.get_or_add_rPr() if hasattr(style_or_run.element, "get_or_add_rPr") else style_or_run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), name)


def setup(doc):
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.0)
    sec.top_margin = sec.bottom_margin = Cm(1.6)
    normal = doc.styles["Normal"]
    # 본문 11pt 고정(제출 요건). 표 안 글자와 캡션도 11pt로 맞춘다.
    normal.font.size = Pt(11)
    set_font(normal)
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.02
    for name, size, color in (("Title", 20, NAVY), ("Heading 1", 14.5, TEAL), ("Heading 2", 12.5, NAVY)):
        st = doc.styles[name]
        st.font.size, st.font.bold = Pt(size), True
        st.font.color.rgb = color
        set_font(st)
        st.paragraph_format.space_before = Pt(10 if name != "Title" else 0)
        st.paragraph_format.space_after = Pt(4)
        st.paragraph_format.keep_with_next = True
    for name in ("List Bullet", "List Number"):
        set_font(doc.styles[name])


def add_runs(par, text, size=None, color=None, bold=None):
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run, is_bold = par.add_run(part[2:-2]), True
        elif part.startswith("`") and part.endswith("`"):
            run, is_bold = par.add_run(part[1:-1]), False
            set_font(run, "Consolas")
            run._element.get_or_add_rPr().find(qn("w:rFonts")).set(qn("w:eastAsia"), FONT)
        else:
            run, is_bold = par.add_run(part), False
        if is_bold or bold:
            run.bold = True
        if size:
            run.font.size = Pt(size)
        if color is not None:
            run.font.color.rgb = color
    return par


def shade(cell, hex_fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcpr.append(shd)


def line_width(text):
    """9pt 기준으로 한 줄의 폭(cm)을 근사한다."""
    total = 0.0
    for ch in text:
        if ord(ch) >= 0x1100:
            total += 0.33
        elif ch in "il.,:;|'!() ":
            total += 0.11
        elif ch.isupper() or ch in "mw@":
            total += 0.21
        else:
            total += 0.17
    return total


def column_widths(rows, total_cm=17.0):
    """내용 길이에 맞춰 열 너비(cm)를 정한다. 가장 긴 낱말은 줄바꿈 없이 들어가게 한다."""
    ideal, minimum = [], []
    for j in range(len(rows[0])):
        want = need = 0.0
        for r in rows:
            for line in re.sub(r"\*\*|`", "", r[j]).split("<br>"):
                want = max(want, line_width(line))
                for token in line.split():
                    need = max(need, min(line_width(token), 3.2))
        ideal.append(want + 0.4)
        minimum.append(need + 0.4)
    if sum(ideal) <= total_cm:
        return [w * total_cm / sum(ideal) for w in ideal]
    if sum(minimum) >= total_cm:
        return [w * total_cm / sum(minimum) for w in minimum]
    extra = total_cm - sum(minimum)
    spare = [max(i - m, 0.0) for i, m in zip(ideal, minimum)]
    return [m + extra * s / sum(spare) for m, s in zip(minimum, spare)]


def add_table(doc, rows):
    header, body = rows[0], rows[1:]
    table = doc.add_table(rows=1, cols=len(header))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, h in enumerate(header):
        cell = table.rows[0].cells[i]
        cell.text = ""
        add_runs(cell.paragraphs[0], h, size=11, bold=True)
        shade(cell, "D9EBEB")
    for r in body:
        cells = table.add_row().cells
        for i, v in enumerate(r):
            cells[i].text = ""
            lines = v.split("<br>")
            for k, line in enumerate(lines):
                par = cells[i].paragraphs[0] if k == 0 else cells[i].add_paragraph()
                add_runs(par, line.strip(), size=11)
    widths = column_widths(rows)
    for j, w in enumerate(widths):
        table.columns[j].width = Cm(w)
    # 짧은 표만 한 쪽에 묶는다. 긴 표를 묶으면 통째로 다음 쪽으로 밀려 앞쪽이 빈다.
    whole = len(table.rows) <= TABLE_SPLIT_ROWS
    for ri, row in enumerate(table.rows):
        trpr = row._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        if ri == 0 and not whole:
            # 쪽을 넘겨 이어 쓸 때 머리글 행을 다시 그린다.
            trpr.append(OxmlElement("w:tblHeader"))
        for j, cell in enumerate(row.cells):
            cell.width = Cm(widths[j])
            for par in cell.paragraphs:
                par.paragraph_format.space_after = Pt(1)
                par.paragraph_format.line_spacing = 1.05
                par.paragraph_format.keep_with_next = (
                    whole and ri < len(table.rows) - 1) or ri == 0
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


CAPTION = re.compile(r"^(표|그림) ?\d+[.:]")


def keep_intro_with_next(doc):
    """표·그림 바로 앞의 문단이 다음 쪽에 혼자 남지 않도록 표·그림과 같은 쪽에 둔다.

    묶음은 '문단 하나 + 표·그림 하나'까지만이다. 캡션을 그 다음 표·그림에 다시 묶으면
    문단-그림-캡션-표가 한 덩어리가 되어 한 쪽에 안 들어가고, 통째로 다음 쪽으로 밀린다.
    """
    for par in doc.paragraphs:
        nxt = par._p.getnext()
        if nxt is None or par.style.name.startswith(("Title", "Heading")):
            continue
        if CAPTION.match(par.text.strip()):
            continue
        if nxt.tag == qn("w:tbl") or nxt.xpath(".//w:drawing") or (
                nxt.tag == qn("w:p") and nxt.xpath("./w:pPr/w:keepNext") and re.match(r"^(표) ?\d+[.:]", "".join(nxt.itertext()).strip())):
            par.paragraph_format.keep_with_next = True


def split_row(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def fit_height(path, width_cm):
    """그림의 가로세로 비율로 높이를 재어 MAX_IMAGE_H_CM 을 넘으면 너비를 줄인다."""
    with open(path, "rb") as fh:
        head = fh.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return width_cm
    px_w, px_h = struct.unpack(">II", head[16:24])
    height_cm = width_cm * px_h / px_w
    if height_cm <= MAX_IMAGE_H_CM:
        return width_cm
    return round(MAX_IMAGE_H_CM * px_w / px_h, 2)


def convert(md_path, out_path):
    base = Path(md_path).parent
    lines = Path(md_path).read_text(encoding="utf-8").splitlines()
    doc = Document()
    setup(doc)
    i, buf = 0, []

    def flush():
        if buf:
            par = doc.add_paragraph()
            add_runs(par, " ".join(s.strip() for s in buf))
            if re.match(r"^(표|그림) ?\d+[.:]", buf[0].strip()):
                par.paragraph_format.keep_with_next = buf[0].strip().startswith("표")
                for r in par.runs:
                    r.font.size, r.bold = Pt(11), True
            buf.clear()

    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            flush(); i += 1; continue
        if s == "<!-- pagebreak -->":
            flush(); doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE); i += 1; continue
        m = re.match(r"^(#{1,3})\s+(.*)$", s)
        if m:
            flush()
            level = len(m.group(1))
            style = {1: "Title", 2: "Heading 1", 3: "Heading 2"}[level]
            par = doc.add_paragraph(style=style)
            add_runs(par, m.group(2))
            i += 1
            if level == 1:
                # 제목 바로 다음 줄이 *…* 한 줄이면 부제목으로 쓴다 (소속·이름).
                j = i
                while j < len(lines) and not lines[j].strip():
                    j += 1
                sub = re.match(r"^\*([^*].*?)\*$", lines[j].strip()) if j < len(lines) else None
                if sub:
                    spar = doc.add_paragraph()
                    add_runs(spar, sub.group(1), size=12, color=GRAY)
                    spar.paragraph_format.space_before = Pt(0)
                    spar.paragraph_format.space_after = Pt(12)
                    spar.paragraph_format.keep_with_next = True
                    i = j + 1
            continue
        m = re.match(r"^!\[(.*?)\]\((.*?)\)(\{width=([\d.]+)\})?$", s)
        if m:
            flush()
            width = float(m.group(4)) if m.group(4) else 15.0
            width = fit_height(base / m.group(2), width)
            doc.add_picture(str(base / m.group(2)), width=Cm(width))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            doc.paragraphs[-1].paragraph_format.keep_with_next = True
            doc.paragraphs[-1].paragraph_format.line_spacing = 1.0   # 배수 줄간격이 그림 높이를 늘리지 않게 한다
            # 바로 다음 줄이 같은 캡션이면 alt 글자로 캡션을 또 만들지 않는다.
            # 둘 다 넣으면 docx 에 "그림 N. …" 이 두 번 찍힌다.
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            nxt = lines[j].strip() if j < len(lines) else ""
            if nxt == m.group(1).strip():
                i = j
            cap = doc.add_paragraph()
            add_runs(cap, m.group(1), size=11, color=GRAY)
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            i += 1; continue
        if s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                if not re.match(r"^\|[\s:|-]+\|$", lines[i].strip()):
                    rows.append(split_row(lines[i]))
                i += 1
            add_table(doc, rows); continue
        m = re.match(r"^(-|\d+\.)\s+(.*)$", s)
        if m:
            flush()
            par = doc.add_paragraph(style="List Bullet" if m.group(1) == "-" else "List Number")
            add_runs(par, m.group(2))
            par.paragraph_format.space_after = Pt(2)
            i += 1; continue
        buf.append(line); i += 1
    flush()
    keep_intro_with_next(doc)
    doc.save(out_path)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("사용: python md_to_docx.py report/report.md report/report.docx")
    convert(sys.argv[1], sys.argv[2])
    print("저장:", sys.argv[2])
