#!/usr/bin/env python3
"""Build the agent_read/ layer: Markdown transcripts, annotation digests and an index.

Read-only towards source files. Run:
    uv run --with pymupdf python tools/build_agent_read.py
"""

from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
from read_documents import read_docx, read_pdf  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "agent_read"
SKIP_DIRS = {".git", "agent_read", "material", "deliverables", "output", "tools", "损坏待修复"}

OWN_GROUPS = [
    ("一手稿件", "一手稿件"),
    ("法国文艺课程（萨特-梅洛庞蒂-布朗肖）", "课程笔记"),
    ("布朗肖/文学，与死亡的权利", "文学与死亡的权利笔记"),
    ("虚无主义海德格尔-神学（相关性可疑）", "虚无主义（低优先级）"),
]


def short_name(stem: str) -> str:
    name = stem
    for pattern in [r"\s*\(Z-Library\)", r"\(OCR\)", r"_可搜索", r"^提取自", r"\s+--\s+.*$", r"\s*\(\d\)$"]:
        name = re.sub(pattern, "", name)
    name = re.sub(r"[\\/:*?\"<>|]", "_", name).strip(" _.")
    return name[:70]


def is_skipped(path: Path) -> bool:
    return any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts)


def pptx_text(path: Path) -> str:
    ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    slides: list[str] = []
    with zipfile.ZipFile(path) as archive:
        names = [n for n in archive.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
        names.sort(key=lambda n: int(re.search(r"(\d+)", n.rsplit("/", 1)[1]).group(1)))
        for index, name in enumerate(names, 1):
            root = ET.fromstring(archive.read(name))
            lines = []
            for para in root.iter(f"{ns}p"):
                text = "".join(t.text or "" for t in para.iter(f"{ns}t")).strip()
                if text:
                    lines.append(text)
            slides.append(f"## 幻灯片 {index}\n\n" + "\n\n".join(lines))
    return "\n\n".join(slides)


def own_group(path: Path) -> str | None:
    rel = path.relative_to(ROOT).as_posix()
    if path.parent == ROOT:
        return "根目录"
    for prefix, label in OWN_GROUPS:
        if rel.startswith(prefix + "/"):
            if path.name.startswith("提取自"):
                return None
            return label
    return None


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def header(source: Path, kind: str, chars: int) -> str:
    rel = source.relative_to(ROOT).as_posix()
    return f"> 来源：`{rel}`  \n> 类型：{kind}  \n> 字数：{chars}  \n> 本文件由 `tools/build_agent_read.py` 生成，勿手改。\n\n"


def build_own(index: list[dict]) -> None:
    candidates = [p for p in ROOT.rglob("*") if p.is_file() and not is_skipped(p)]
    candidates = [p for p in candidates if p.suffix.lower() in {".docx", ".txt", ".pptx"}]
    docx_stems = {(p.parent, p.stem) for p in candidates if p.suffix.lower() == ".docx"}
    for path in sorted(candidates):
        group = own_group(path)
        if group is None:
            continue
        suffix = path.suffix.lower()
        if suffix == ".txt" and (path.parent, path.stem) in docx_stems:
            continue
        try:
            if suffix == ".docx":
                text = read_docx(path, include_text=True).get("text", "")
            elif suffix == ".pptx":
                text = pptx_text(path)
            else:
                text = path.read_text(encoding="utf-8", errors="replace")
        except Exception as error:  # noqa: BLE001
            index.append({"section": "自有文字", "group": group, "source": path, "target": None, "chars": 0, "note": f"读取失败：{error}"})
            continue
        target = OUT / "own" / group / f"{short_name(path.stem)}.md"
        body = header(path, suffix.lstrip("."), len(text)) + f"# {path.stem}\n\n" + text.strip() + "\n"
        write(target, body)
        index.append({"section": "自有文字", "group": group, "source": path, "target": target, "chars": len(text), "note": ""})


def build_pdfs(index: list[dict]) -> None:
    pdfs = sorted(p for p in ROOT.rglob("*.pdf") if p.is_file() and not is_skipped(p))
    used: set[str] = set()
    for path in pdfs:
        name = short_name(path.stem)
        if "OCR" in path.stem:
            name += "（OCR）"
        base, counter = name, 2
        while name in used:
            name, counter = f"{base}-{counter}", counter + 1
        used.add(name)
        try:
            result = read_pdf(path, include_text=True)
        except Exception as error:  # noqa: BLE001
            index.append({"section": "PDF", "group": path.parent.relative_to(ROOT).as_posix(), "source": path, "target": None, "chars": 0, "note": f"读取失败：{error}", "annots": 0, "notes": 0, "pages": 0})
            continue
        text = result.get("text", "")
        plain_chars = len(re.sub(r"===== 第 \d+ 页 =====|\s", "", text))
        target = OUT / "sources" / f"{name}.md"
        write(target, header(path, f"pdf，{result.get('pages')} 页", plain_chars) + f"# {path.stem}\n\n页码均为 PDF 物理页码，引用时需换算为印刷页码。\n\n" + text + "\n")
        annots = [a for a in result["annotations"] if a["type"] not in {"Link", "Widget", "Popup"}]
        annot_target = None
        if annots:
            annot_target = OUT / "annotations" / f"{name}.md"
            lines = [header(path, "PDF 批注汇编", len(annots)), f"# 批注：{path.stem}\n", f"共 {len(annots)} 条，其中手写批注 {sum(bool(a['content'].strip()) for a in annots)} 条。\n"]
            for a in annots:
                lines.append(f"\n### PDF 第 {a['page']} 页 · {a['type']}\n")
                if a["selected_text"].strip():
                    lines.append("> " + a["selected_text"].strip().replace("\n", "\n> ") + "\n")
                if a["content"].strip():
                    lines.append(f"\n**我的批注**：{a['content'].strip()}\n")
            write(annot_target, "".join(lines))
        index.append({
            "section": "PDF", "group": path.parent.relative_to(ROOT).as_posix(), "source": path,
            "target": target, "annot_target": annot_target, "chars": plain_chars,
            "pages": result.get("pages"), "annots": len(annots),
            "notes": sum(bool(a["content"].strip()) for a in annots), "note": "无文本层（扫描件）" if plain_chars < 2000 else "",
        })


def link(target: Path | None) -> str:
    if target is None:
        return "—"
    rel = target.relative_to(OUT).as_posix()
    return f"[{target.stem}](<{rel}>)"


def build_index(index: list[dict]) -> None:
    lines = [
        "# agent_read 索引\n\n",
        "可读层：原始文件的 Markdown 转写与批注汇编，由 `tools/build_agent_read.py` 生成。原始文件仍在原目录，**只读**。\n\n",
        "- `own/`：作者本人写的稿件、笔记、PPT（docx 与同名 txt 只保留 docx 版本）\n",
        "- `annotations/`：作者在 PDF 上的高亮与手写批注（按 PDF 物理页码）\n",
        "- `sources/`：PDF 全文（按页分隔，用于检索引文与核对页码）\n\n",
        "## 一、自有文字（第一优先级）\n\n| 分组 | 文件 | 字数 | 原文件 | 备注 |\n|---|---|---:|---|---|\n",
    ]
    for item in [i for i in index if i["section"] == "自有文字"]:
        lines.append(f"| {item['group']} | {link(item['target'])} | {item['chars']} | `{item['source'].relative_to(ROOT).as_posix()}` | {item['note']} |\n")
    lines.append("\n## 二、PDF（批注为第二优先级）\n\n| 目录 | 全文 | 页数 | 批注 | 手写批注 | 批注汇编 | 备注 |\n|---|---|---:|---:|---:|---|---|\n")
    for item in [i for i in index if i["section"] == "PDF"]:
        lines.append(f"| {item['group']} | {link(item['target'])} | {item.get('pages', 0)} | {item.get('annots', 0)} | {item.get('notes', 0)} | {link(item.get('annot_target'))} | {item['note']} |\n")
    write(OUT / "INDEX.md", "".join(lines))


def main() -> int:
    index: list[dict] = []
    build_own(index)
    build_pdfs(index)
    build_index(index)
    print(f"own={sum(i['section'] == '自有文字' for i in index)} pdf={sum(i['section'] == 'PDF' for i in index)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
