#!/usr/bin/env python3
"""Merge material/draft/*.md into deliverables/论文初稿.md and a .docx with footnotes.

    UV_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple uv run --with pypandoc_binary python tools/build_deliverable.py
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRAFT = ROOT / "material" / "draft"
OUT = ROOT / "deliverables"
ORDER = [
    "01-摘要.md",
    "00-绪论.md",
    "11-萨特.md",
    "12-梅洛庞蒂.md",
    "13-过渡.md",
    "21-文学与死亡的权利.md",
    "22-文学空间.md",
    "23-禁令与神圣.md",
    "31-il-y-a.md",
    "32-中性与他人.md",
    "33-无限之债.md",
    "40-结论.md",
    "90-参考文献.md",
]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    parts = [(DRAFT / name).read_text(encoding="utf-8").strip() for name in ORDER]
    body = "\n\n".join(parts) + "\n"
    target = OUT / "论文初稿.md"
    target.write_text(body, encoding="utf-8")

    plain = re.sub(r"\[\^[^\]]+\]", "", body)
    plain = re.sub(r"^#+ ", "", plain, flags=re.M)
    chars = len(re.sub(r"\s", "", plain))
    notes = len(re.findall(r"^\[\^[^\]]+\]:", body, flags=re.M))
    print(f"chars={chars} footnotes={notes}")

    import pypandoc

    pandoc = pypandoc.get_pandoc_path()
    Path(pandoc).chmod(0o755)
    pypandoc.convert_file(
        str(target),
        "docx",
        outputfile=str(OUT / "论文初稿.docx"),
        extra_args=["--toc", "--toc-depth=2", "-f", "markdown+footnotes+pipe_tables", "--shift-heading-level-by=0"],
    )
    print("docx written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
