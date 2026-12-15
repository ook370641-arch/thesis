#!/usr/bin/env python3
"""Build deliverables/论文初稿.md and a formatted .docx from material/draft3.

Run:
    UV_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple \
      uv run --with pypandoc_binary --with python-docx python tools/build_docx.py
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
DRAFT = ROOT / "material" / "draft3"
OUT = ROOT / "deliverables"
ORDER = [
    "01-摘要.md",
    "00-导论.md",
    "11-heidegger.md",
    "12-sartre.md",
    "13-merleau.md",
    "14-过渡.md",
    "21-文学与死亡的权利.md",
    "22-文学空间.md",
    "23-外部与中性.md",
    "31-禁令与神圣.md",
    "32-否定神学.md",
    "33-无神圣的神圣.md",
    "34-马里翁.md",
    "41-il-y-a.md",
    "42-中性与他人.md",
    "43-无限之债.md",
    "40-结论.md",
    "90-参考文献.md",
]

EA_BODY = "宋体"
EA_HEAD = "黑体"
EA_KAI = "楷体"
ASCII_BODY = "Times New Roman"

# 正文固定行距（约 1.5 倍，五号）。用固定值而非「1.5 倍」，可使不同机器上
# 宋体/Songti SC 等替换字体的行高差异不影响分页，目录页码才稳定。
BODY_LINE = 20
BLACK = RGBColor(0, 0, 0)


def set_run_fonts(run, ascii_font: str, ea_font: str, size: float, bold: bool | None = None):
    run.font.name = ascii_font
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)
    rfonts.set(qn("w:eastAsia"), ea_font)
    rfonts.set(qn("w:cs"), ascii_font)


def set_style_fonts(style, ascii_font: str, ea_font: str, size: float, bold: bool | None = None):
    style.font.name = ascii_font
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor(0, 0, 0)
    if bold is not None:
        style.font.bold = bold
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)
    rfonts.set(qn("w:eastAsia"), ea_font)
    rfonts.set(qn("w:cs"), ascii_font)


def ensure_style(doc, name: str, kind=WD_STYLE_TYPE.PARAGRAPH):
    try:
        return doc.styles[name]
    except KeyError:
        return doc.styles.add_style(name, kind)


def build_reference(path: Path):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(3.17)
    sec.right_margin = Cm(3.17)

    normal = doc.styles["Normal"]
    set_style_fonts(normal, ASCII_BODY, EA_BODY, 10.5)
    normal.paragraph_format.line_spacing = Pt(BODY_LINE)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)

    body = ensure_style(doc, "Body Text")
    body.base_style = normal
    set_style_fonts(body, ASCII_BODY, EA_BODY, 10.5)
    body.paragraph_format.first_line_indent = Pt(21)
    body.paragraph_format.line_spacing = Pt(BODY_LINE)
    body.paragraph_format.space_before = Pt(0)
    body.paragraph_format.space_after = Pt(0)
    body.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    first = ensure_style(doc, "First Paragraph")
    first.base_style = body
    set_style_fonts(first, ASCII_BODY, EA_BODY, 10.5)
    first.paragraph_format.first_line_indent = Pt(21)
    first.paragraph_format.line_spacing = Pt(BODY_LINE)
    first.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    block = ensure_style(doc, "Block Text")
    block.base_style = normal
    set_style_fonts(block, ASCII_BODY, EA_KAI, 10.5)
    block.paragraph_format.left_indent = Pt(21)
    block.paragraph_format.right_indent = Pt(21)
    block.paragraph_format.first_line_indent = Pt(0)
    block.paragraph_format.line_spacing = Pt(BODY_LINE)
    block.paragraph_format.space_before = Pt(6)
    block.paragraph_format.space_after = Pt(6)

    h1 = doc.styles["Heading 1"]
    set_style_fonts(h1, ASCII_BODY, EA_HEAD, 14, bold=False)
    h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.paragraph_format.space_before = Pt(0)
    h1.paragraph_format.space_after = Pt(18)
    h1.paragraph_format.page_break_before = True
    h1.paragraph_format.keep_with_next = True

    h2 = doc.styles["Heading 2"]
    set_style_fonts(h2, ASCII_BODY, EA_HEAD, 12, bold=False)
    h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h2.paragraph_format.space_before = Pt(12)
    h2.paragraph_format.space_after = Pt(6)
    h2.paragraph_format.keep_with_next = True

    h3 = doc.styles["Heading 3"]
    set_style_fonts(h3, ASCII_BODY, EA_HEAD, 10.5, bold=False)
    h3.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h3.paragraph_format.space_before = Pt(6)
    h3.paragraph_format.space_after = Pt(3)
    h3.paragraph_format.keep_with_next = True

    fn = ensure_style(doc, "Footnote Text")
    set_style_fonts(fn, ASCII_BODY, EA_BODY, 9)
    fn.paragraph_format.line_spacing = 1.0
    fn.paragraph_format.space_before = Pt(0)
    fn.paragraph_format.space_after = Pt(0)
    fn.paragraph_format.first_line_indent = Pt(0)

    fnr = ensure_style(doc, "Footnote Reference", WD_STYLE_TYPE.CHARACTER)
    set_style_fonts(fnr, ASCII_BODY, EA_BODY, 9)
    fnr.font.superscript = True

    toc_head = doc.styles["TOC Heading"]
    set_style_fonts(toc_head, ASCII_BODY, EA_HEAD, 14, bold=False)
    toc_head.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    toc_head.paragraph_format.space_before = Pt(0)
    toc_head.paragraph_format.space_after = Pt(18)
    toc_head.paragraph_format.page_break_before = True

    for name, indent in (("TOC 1", 0), ("TOC 2", 21)):
        st = ensure_style(doc, name)
        set_style_fonts(st, ASCII_BODY, EA_BODY, 10.5)
        st.paragraph_format.left_indent = Pt(indent)
        st.paragraph_format.first_line_indent = Pt(0)
        st.paragraph_format.line_spacing = Pt(17)
        st.paragraph_format.space_before = Pt(0)
        st.paragraph_format.space_after = Pt(0)
        st.paragraph_format.tab_stops.add_tab_stop(Cm(14.6), alignment=2, leader=1)

    title = doc.styles["Title"]
    set_style_fonts(title, ASCII_BODY, EA_HEAD, 26, bold=False)
    title.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.save(path)


def add_page_number_footer(section):
    section.different_first_page_header_footer = True
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    set_run_fonts(run, ASCII_BODY, EA_BODY, 9)
    begin = OxmlElement("w:fldChar"); begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = " PAGE "
    sep = OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"), "separate")
    txt = OxmlElement("w:t"); txt.text = "1"
    end = OxmlElement("w:fldChar"); end.set(qn("w:fldCharType"), "end")
    for el in (begin, instr, sep, txt, end):
        run._r.append(el)


def style_abstract(doc):
    """摘要与 Abstract 正文：楷体（英文 Times）小四，行距 22 磅，首行缩进 2 字符。"""
    inside = None
    for p in doc.paragraphs:
        if p.style.name == "Heading 1":
            t = p.text.strip()
            if t == "摘要":
                inside = "cn"
                continue
            if t == "Abstract":
                inside = "en"
                continue
            inside = None
        if not inside:
            continue
        ea = EA_KAI if inside == "cn" else EA_BODY
        pf = p.paragraph_format
        pf.line_spacing = Pt(22)
        pf.first_line_indent = Pt(24)
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        for r in p.runs:
            set_run_fonts(r, ASCII_BODY, ea, 12)
        if inside == "cn" and p.text.strip().startswith("关键词") and p.runs:
            p.runs[0].bold = True


def style_references(doc):
    """参考文献条目：悬挂缩进 2 字符、左对齐（避免中英混排被拉开）、行距 20 磅。"""
    inside = False
    for p in doc.paragraphs:
        if p.style.name == "Heading 1":
            inside = p.text.strip() == "参考文献"
            continue
        if not inside:
            continue
        if p.style.name == "Heading 2" or not p.text.strip():
            continue
        pf = p.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.left_indent = Pt(21)
        pf.first_line_indent = Pt(-21)
        pf.line_spacing = Pt(BODY_LINE)
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)


def toc_entries(doc):
    """一级、二级标题，用于目录。参考文献下的分组标题不进目录。"""
    out = []
    in_biblio = False
    for p in doc.paragraphs:
        style = p.style.name
        text = p.text.strip()
        if not text:
            continue
        if style == "Heading 1":
            if text.startswith("目"):
                continue
            in_biblio = text == "参考文献"
            out.append((1, text))
        elif style == "Heading 2" and not in_biblio:
            out.append((2, text))
    return out


def add_static_toc(doc, entries, pages):
    """生成静态目录（不依赖 F9 更新域），插到绪论之前。"""
    created = []
    head = doc.add_paragraph("目　　录", style="TOC Heading")
    created.append(head._p)
    last_level = 0
    for level, text in entries:
        p = doc.add_paragraph(style=f"TOC {level}")
        pf = p.paragraph_format
        pf.line_spacing = Pt(17)
        pf.first_line_indent = Pt(0)
        pf.space_after = Pt(0)
        pf.space_before = Pt(7) if level == 1 and last_level else Pt(0)
        last_level = level
        r = p.add_run(text)
        set_run_fonts(r, ASCII_BODY, EA_BODY, 10.5)
        r2 = p.add_run("\t")
        set_run_fonts(r2, ASCII_BODY, EA_BODY, 10.5)
        r3 = p.add_run(str(pages.get(text, "")))
        set_run_fonts(r3, ASCII_BODY, EA_BODY, 10.5)
        created.append(p._p)
    return created


def build_cover(doc, logo: Path):
    created = []

    def para(text="", size=12, ea=EA_BODY, ascii_font=ASCII_BODY, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = Pt(round(size * 1.6))
        if text:
            r = p.add_run(text)
            set_run_fonts(r, ascii_font, ea, size, bold)
        created.append(p._p)
        return p

    for _ in range(2):
        para("", 12)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = Pt(120)
    p.add_run().add_picture(str(logo), width=Cm(3.4))
    created.append(p._p)
    for _ in range(2):
        para("", 12)
    para("硕士研究生学位论文", 30, EA_HEAD, EA_HEAD)
    for _ in range(2):
        para("", 12)
    para("现象与还原的极限", 22, EA_HEAD, EA_HEAD)
    para("——论布朗肖的文学现象学", 15, EA_HEAD, EA_HEAD)
    for _ in range(3):
        para("", 12)

    fields = [
        ("论文题目", "现象与还原的极限——论布朗肖的文学现象学"),
        ("姓　　名", "余浩洋"),
        ("学　　号", "502024010033"),
        ("院　　系", "哲学学院"),
        ("专　　业", "外国哲学"),
        ("指导教师", "王恒　教授"),
    ]
    table = doc.add_table(rows=len(fields), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.columns[0].width = Cm(3.6)
    table.columns[1].width = Cm(11.0)
    for row, (label, value) in zip(table.rows, fields):
        row.cells[0].width = Cm(3.6)
        row.cells[1].width = Cm(11.0)
        c0 = row.cells[0].paragraphs[0]
        c0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        c0.paragraph_format.line_spacing = Pt(30)
        c0.paragraph_format.space_after = Pt(0)
        r0 = c0.add_run(label + "：")
        set_run_fonts(r0, ASCII_BODY, EA_HEAD, 12)
        c1 = row.cells[1].paragraphs[0]
        c1.alignment = WD_ALIGN_PARAGRAPH.LEFT
        c1.paragraph_format.line_spacing = Pt(30)
        c1.paragraph_format.space_after = Pt(0)
        r1 = c1.add_run(value)
        set_run_fonts(r1, ASCII_BODY, EA_BODY, 12)
        r1.underline = True
    created.append(table._tbl)

    for _ in range(2):
        para("", 12)
    para("2026 年 12 月", 14, EA_BODY, ASCII_BODY)
    return created


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    def renumber(text: str, idx: int) -> str:
        mapping: dict[str, str] = {}

        def repl(m):
            label = m.group(1)
            if label not in mapping:
                mapping[label] = f"{idx}-{len(mapping) + 1}"
            return f"[^{mapping[label]}]"

        return re.sub(r"\[\^([^\]]+)\]", repl, text)

    body = "\n\n".join(
        renumber((DRAFT / n).read_text(encoding="utf-8").strip(), i)
        for i, n in enumerate(ORDER, 1)
    ) + "\n"
    md = OUT / "论文初稿.md"
    md.write_text(body, encoding="utf-8")

    plain = re.sub(r"\[\^[^\]]+\]", "", body)
    plain = re.sub(r"^#+ ", "", plain, flags=re.M)
    chars = len(re.sub(r"\s", "", plain))
    notes = len(re.findall(r"^\[\^[^\]]+\]:", body, flags=re.M))
    print(f"chars={chars} footnotes={notes}")

    ref = ROOT / "material" / "reference.docx"
    build_reference(ref)

    import pypandoc

    pandoc = pypandoc.get_pandoc_path()
    Path(pandoc).chmod(0o755)
    raw = ROOT / "material" / "raw.docx"
    pypandoc.convert_file(
        str(md),
        "docx",
        outputfile=str(raw),
        extra_args=[
            "--reference-doc", str(ref),
            "-f", "markdown+footnotes+pipe_tables",
            "--shift-heading-level-by=0",
        ],
    )

    doc = Document(raw)
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(3.17)
    sec.right_margin = Cm(3.17)
    add_page_number_footer(sec)

    pgnum = OxmlElement("w:pgNumType")
    pgnum.set(qn("w:start"), "0")
    sec._sectPr.append(pgnum)

    # 目录：独立一页，位于摘要与 Abstract 之后、正文之前
    style_abstract(doc)
    style_references(doc)

    intro_p = None
    for p in doc.paragraphs:
        if p.style.name == "Heading 1" and p.text.strip().startswith(("导论", "绪论")):
            intro_p = p
            break
    if intro_p is None:
        raise RuntimeError("导论 heading not found")

    entries = toc_entries(doc)
    pages = {}
    pages_file = ROOT / "material" / "toc_pages.json"
    if pages_file.exists():
        import json

        pages = json.loads(pages_file.read_text(encoding="utf-8"))
    for level, text in entries:
        pages.setdefault(text, "1")

    for el in add_static_toc(doc, entries, pages):
        doc.element.body.remove(el)
        intro_p._p.addprevious(el)
    toc_entries_used = len(entries)

    # cover at the very beginning
    logo = Path("/tmp/thesis_cover/word/media/image1.png")
    if not logo.exists():
        raise RuntimeError("cover logo missing")
    elements = build_cover(doc, logo)
    first = doc.element.body[0]
    for el in elements:
        doc.element.body.remove(el)
        first.addprevious(el)

    target = OUT / "论文初稿.docx"
    doc.save(target)
    print("docx written:", target)
    print("toc entries:", toc_entries_used)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
