#!/usr/bin/env python3
"""从 PDF 中测量各级标题所在页码，写入 material/toc_pages.json。

用法：
    uv run --with pymupdf --with python-docx python tools/measure_toc.py output/pdf/t2.pdf

页码语义：PDF 索引即页脚显示的页码（封面为 0）。
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pymupdf
from docx import Document

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))


def norm(s: str) -> str:
    return re.sub(r"\s+", "", s).replace("\u3000", "")


def main() -> int:
    pdf = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "output" / "pdf" / "t2.pdf")
    doc = Document(ROOT / "deliverables" / "论文初稿.docx")

    from build_docx import toc_entries

    entries = toc_entries(doc)
    pages = [[norm(ln) for ln in p.get_text().splitlines()] for p in pymupdf.open(pdf)]

    toc_page = next(i for i, lines in enumerate(pages) if "目录" in "".join(lines[:4]))
    result = {}
    missing = []
    for level, text in entries:
        key = norm(text)
        hit = None
        for i, lines in enumerate(pages):
            if key in lines:
                hit = i
                break
        if hit is None:
            missing.append(text)
            continue
        result[text] = hit
        print(f"{level}  {hit:>3}  {text}")

    if missing:
        print("MISSING:", missing)
    out = ROOT / "material" / "toc_pages.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("pages:", len(pages), "toc page:", toc_page, "written:", out, "missing:", len(missing))
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
