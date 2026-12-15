#!/usr/bin/env python3
"""用本机可用的中文字体替身渲染 PDF。

交付的 .docx 声明宋体/黑体/楷体（Windows Word 上正确显示）；本机没有这些字体，
WPS 会把它们全部回退成 PingFang（无衬线），排版难看。这里生成一份仅用于渲染的
副本，把东亚字体换成 Songti SC / PingFang SC，再用 wpscli 转 PDF。

正文使用固定行距，且中文字形宽度恒为 1em，因此替换字体不改变换行与分页，
PDF 页码与 docx 一致。

用法：
    python tools/render_pdf.py [--out deliverables/论文初稿.pdf]
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "deliverables" / "论文初稿.docx"
WORK = ROOT / "output" / "pdf"
WPS = "/Applications/wpsoffice.app/Contents/MacOS/wpscli"

MAP = {"宋体": "Songti SC", "黑体": "Heiti SC", "楷体": "Songti SC"}


def swap_fonts(src: Path, dst: Path):
    zin = zipfile.ZipFile(src)
    zout = zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED)
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename.endswith(".xml") and item.filename.startswith("word/"):
            text = data.decode("utf-8")
            for old, new in MAP.items():
                text = text.replace(f'"{old}"', f'"{new}"')
            if item.filename == "word/styles.xml":
                text = bold_headings(text)
            data = text.encode("utf-8")
        zout.writestr(item, data)
    zout.close()
    zin.close()


def bold_headings(xml: str) -> str:
    """渲染副本专用：给 1-3 级标题样式加 <w:b/>，让回退字体也有黑体的分量。"""
    from lxml import etree

    W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    root = etree.fromstring(xml.encode("utf-8"))
    for st in root.findall("{%s}style" % W):
        if st.get("{%s}styleId" % W) not in ("3", "4", "5"):
            continue
        rpr = st.find("{%s}rPr" % W)
        if rpr is None:
            rpr = etree.SubElement(st, "{%s}rPr" % W)
        if rpr.find("{%s}b" % W) is None:
            rpr.insert(0, etree.Element("{%s}b" % W))
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8").decode("utf-8")


def main() -> int:
    WORK.mkdir(parents=True, exist_ok=True)
    render_docx = WORK / "render.docx"
    swap_fonts(SRC, render_docx)

    if not Path(WPS).exists():
        print("wpscli 不存在")
        return 1
    (WORK / "render.pdf").unlink(missing_ok=True)
    subprocess.run([WPS, "word2pdf", str(render_docx), "--output", str(WORK)], check=True)
    pdf = WORK / "render.pdf"
    if not pdf.exists():
        print("转换失败")
        return 1

    out = WORK.parent / "preview.pdf"
    if "--out" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--out") + 1]).resolve()
    shutil.copyfile(pdf, out)
    print("pdf:", out, pdf.stat().st_size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
