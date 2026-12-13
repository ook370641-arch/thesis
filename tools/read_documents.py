#!/usr/bin/env python3
"""Read DOCX text/comments and PDF text/annotations without Microsoft Office."""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import sys
import zipfile
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
W15 = "http://schemas.microsoft.com/office/word/2012/wordml"
NS = {"w": W, "w14": W14, "w15": W15}
MARKUP_TYPES = {"Highlight", "Underline", "StrikeOut", "Squiggly"}


def w(tag: str) -> str:
    return f"{{{W}}}{tag}"


def read_bytes(path: Path) -> bytes:
    """Extended paths are required for some of this project's long filenames."""
    name = str(path.absolute())
    if os.name == "nt" and not name.startswith("\\\\?\\"):
        name = "\\\\?\\" + name
    with open(name, "rb") as stream:
        return stream.read()


def xml_root(archive: zipfile.ZipFile, name: str) -> ET.Element | None:
    try:
        return ET.fromstring(archive.read(name))
    except KeyError:
        return None


def paragraph_text(paragraph: ET.Element, include_deleted: bool = False) -> str:
    out: list[str] = []

    def visit(element: ET.Element, deleted: bool = False) -> None:
        deleted = deleted or element.tag == w("del")
        if element.tag == w("t") or (include_deleted and element.tag == w("delText")):
            if not deleted or include_deleted:
                out.append(element.text or "")
        elif not deleted:
            if element.tag == w("tab"):
                out.append("\t")
            elif element.tag in {w("br"), w("cr")}:
                out.append("\n")
            elif element.tag == w("noBreakHyphen"):
                out.append("-")
        for child in element:
            visit(child, deleted)

    visit(paragraph)
    return "".join(out).strip()


def story_parts(archive: zipfile.ZipFile) -> list[str]:
    names = set(archive.namelist())
    ordered = ["word/document.xml", "word/footnotes.xml", "word/endnotes.xml"]
    ordered += sorted(
        name
        for name in names
        if re.fullmatch(r"word/(header|footer)\d+\.xml", name)
    )
    return [name for name in ordered if name in names]


def collect_comment_anchors(
    root: ET.Element, part: str
) -> tuple[dict[str, dict[str, Any]], list[str]]:
    anchors: dict[str, dict[str, Any]] = {}
    paragraphs: list[str] = []
    active: set[str] = set()

    for index, paragraph in enumerate(root.findall(".//w:p", NS), 1):
        text = paragraph_text(paragraph)
        paragraphs.append(text)
        selected: dict[str, list[str]] = {}
        contexts: set[str] = set()

        def ensure(cid: str) -> dict[str, Any]:
            return anchors.setdefault(
                cid, {"selected_parts": [], "contexts": [], "parts": set()}
            )

        def visit(element: ET.Element, deleted: bool = False) -> None:
            nonlocal selected
            deleted = deleted or element.tag == w("del")
            if element.tag == w("commentRangeStart"):
                cid = element.get(w("id"))
                if cid is not None:
                    active.add(cid)
                    contexts.add(cid)
                    ensure(cid)["parts"].add(part)
            elif element.tag == w("commentRangeEnd"):
                cid = element.get(w("id"))
                if cid is not None:
                    active.discard(cid)
                    contexts.add(cid)
                    ensure(cid)["parts"].add(part)
            elif element.tag == w("commentReference"):
                cid = element.get(w("id"))
                if cid is not None:
                    contexts.add(cid)
                    ensure(cid)["parts"].add(part)
            elif not deleted and element.tag in {w("t"), w("tab"), w("br"), w("cr")}:
                if element.tag == w("t"):
                    value = element.text or ""
                elif element.tag == w("tab"):
                    value = "\t"
                else:
                    value = "\n"
                for cid in active:
                    selected.setdefault(cid, []).append(value)
                    ensure(cid)["parts"].add(part)
            for child in element:
                visit(child, deleted)

        visit(paragraph)
        for cid in active | contexts | set(selected):
            info = ensure(cid)
            context = {"part": part, "paragraph": index, "text": text}
            if context not in info["contexts"]:
                info["contexts"].append(context)
        for cid, pieces in selected.items():
            value = "".join(pieces).strip()
            if value:
                ensure(cid)["selected_parts"].append(value)

    return anchors, paragraphs


def read_docx(path: Path, include_text: bool = False) -> dict[str, Any]:
    result: dict[str, Any] = {
        "file": str(path),
        "kind": "docx",
        "status": "ok",
        "comments": [],
        "comment_count": 0,
        "comments_with_notes": 0,
    }
    with zipfile.ZipFile(io.BytesIO(read_bytes(path))) as archive:
        comments_root = xml_root(archive, "word/comments.xml")
        comments: dict[str, dict[str, Any]] = {}
        para_to_comment: dict[str, str] = {}
        if comments_root is not None:
            for comment in comments_root.findall("w:comment", NS):
                cid = comment.get(w("id"))
                if cid is None:
                    continue
                bodies = [
                    paragraph_text(p)
                    for p in comment.findall("w:p", NS)
                    if paragraph_text(p)
                ]
                comments[cid] = {
                    "id": cid,
                    "author": comment.get(w("author"), ""),
                    "date": comment.get(w("date"), ""),
                    "initials": comment.get(w("initials"), ""),
                    "content": "\n".join(bodies),
                    "resolved": False,
                    "parent_id": None,
                    "selected_text": "",
                    "contexts": [],
                }
                for paragraph in comment.findall("w:p", NS):
                    para_id = paragraph.get(f"{{{W14}}}paraId")
                    if para_id:
                        para_to_comment[para_id] = cid

        extended = xml_root(archive, "word/commentsExtended.xml")
        if extended is not None:
            for item in extended.findall("w15:commentEx", NS):
                para_id = item.get(f"{{{W15}}}paraId")
                cid = para_to_comment.get(para_id or "")
                if cid is None:
                    continue
                comments[cid]["resolved"] = item.get(f"{{{W15}}}done") == "1"
                parent_para = item.get(f"{{{W15}}}paraIdParent")
                comments[cid]["parent_id"] = para_to_comment.get(parent_para or "")

        all_anchors: dict[str, dict[str, Any]] = {}
        text_sections: list[str] = []
        insertions = deletions = 0
        for part in story_parts(archive):
            root = xml_root(archive, part)
            if root is None:
                continue
            insertions += len(root.findall(".//w:ins", NS))
            deletions += len(root.findall(".//w:del", NS))
            anchors, paragraphs = collect_comment_anchors(root, part)
            for cid, info in anchors.items():
                target = all_anchors.setdefault(
                    cid, {"selected_parts": [], "contexts": [], "parts": set()}
                )
                target["selected_parts"].extend(info["selected_parts"])
                target["contexts"].extend(info["contexts"])
                target["parts"].update(info["parts"])
            if include_text and paragraphs:
                label = "" if part == "word/document.xml" else f"[{part}]\n"
                text_sections.append(label + "\n\n".join(p for p in paragraphs if p))

        for cid, comment in comments.items():
            anchor = all_anchors.get(cid, {})
            comment["selected_text"] = "\n".join(anchor.get("selected_parts", []))
            comment["contexts"] = anchor.get("contexts", [])
            comment["anchor_parts"] = sorted(anchor.get("parts", set()))
            comment["anchor_found"] = bool(anchor)

        result["comments"] = sorted(
            comments.values(),
            key=lambda c: (0, int(c["id"])) if c["id"].isdigit() else (1, c["id"]),
        )
        result["comment_count"] = len(comments)
        result["comments_with_notes"] = sum(bool(c["content"].strip()) for c in comments.values())
        result["unanchored_comment_count"] = sum(not c["anchor_found"] for c in comments.values())
        result["tracked_insertions"] = insertions
        result["tracked_deletions"] = deletions
        if include_text:
            result["text"] = "\n\n".join(text_sections)
    return result


def annotation_text(page: Any, annot: Any, raw_page: dict[str, Any] | None = None) -> str:
    if annot.type[1] not in MARKUP_TYPES:
        return ""
    vertices = annot.vertices or []
    clips: list[Any] = []
    for index in range(0, len(vertices) - 3, 4):
        try:
            import pymupdf

            clips.append(pymupdf.Quad(vertices[index : index + 4]).rect)
        except Exception:
            pass
    if not clips:
        clips.append(annot.rect)
    pieces: list[str] = []
    for clip in clips:
        # Rectangle-only extraction also catches descenders from adjacent lines.
        # Character centres follow the actual highlighted line and allow partial words.
        lines: list[str] = []
        raw = raw_page if raw_page is not None else page.get_text("rawdict", clip=clip, sort=True)
        for block in raw.get("blocks", []):
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                chars: list[str] = []
                for span in line.get("spans", []):
                    for char in span.get("chars", []):
                        x0, y0, x1, y1 = char["bbox"]
                        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                        if clip.x0 <= cx <= clip.x1 and clip.y0 <= cy <= clip.y1:
                            chars.append(char["c"])
                value = "".join(chars).strip()
                if value:
                    lines.append(value)
        if lines:
            pieces.append("\n".join(lines))
    return "\n".join(pieces)


def read_pdf(path: Path, include_text: bool = False) -> dict[str, Any]:
    import pymupdf

    data = read_bytes(path)
    if b"%PDF-" not in data[:1024]:
        raise ValueError("Invalid PDF header; the file content is not a PDF (often an HTML/XML error page)")
    result: dict[str, Any] = {
        "file": str(path),
        "kind": "pdf",
        "status": "ok",
        "annotations": [],
        "annotation_count": 0,
        "annotations_with_notes": 0,
    }
    document = pymupdf.open(stream=data, filetype="pdf")
    result["pages"] = len(document)
    pages_text: list[str] = []
    for page_index, page in enumerate(document, 1):
        annotations = list(page.annots() or [])
        raw_page: dict[str, Any] | None = None
        if any(annot.type[1] in MARKUP_TYPES for annot in annotations):
            raw_page = page.get_text("rawdict", sort=True)
        for annot in annotations:
            info = annot.info or {}
            result["annotations"].append(
                {
                    "id": annot.xref,
                    "page": page_index,
                    "type": annot.type[1],
                    "author": info.get("title", ""),
                    "subject": info.get("subject", ""),
                    "content": info.get("content", ""),
                    "created": info.get("creationDate", ""),
                    "modified": info.get("modDate", ""),
                    "rect": [round(value, 3) for value in annot.rect],
                    "selected_text": annotation_text(page, annot, raw_page),
                }
            )
        if include_text:
            pages_text.append(f"===== 第 {page_index} 页 =====\n\n{page.get_text('text', sort=True)}")
    result["annotation_count"] = len(result["annotations"])
    result["annotations_with_notes"] = sum(
        bool(a["content"].strip()) for a in result["annotations"]
    )
    result["annotations_with_selected_text"] = sum(
        bool(a["selected_text"].strip()) for a in result["annotations"]
    )
    if include_text:
        result["text"] = "\n\n".join(pages_text)
    document.close()
    return result


def read_document(path: Path, include_text: bool = False) -> dict[str, Any]:
    try:
        if path.suffix.lower() == ".docx":
            return read_docx(path, include_text)
        if path.suffix.lower() == ".pdf":
            return read_pdf(path, include_text)
        raise ValueError(f"Unsupported format: {path.suffix}")
    except Exception as error:
        return {
            "file": str(path),
            "kind": path.suffix.lower().lstrip("."),
            "status": "error",
            "error": f"{type(error).__name__}: {error}",
        }


def count_of(item: dict[str, Any]) -> int:
    return item.get("comment_count", item.get("annotation_count", 0))


def annotations_of(item: dict[str, Any]) -> list[dict[str, Any]]:
    return item.get("comments", item.get("annotations", []))


def markdown_report(results: list[dict[str, Any]], root: Path) -> str:
    errors = [item for item in results if item["status"] == "error"]
    annotated = [item for item in results if count_of(item)]
    lines = [
        "# Word 与 PDF 批注总览",
        "",
        f"- 扫描文件：{len(results)}",
        f"- 含批注文件：{len(annotated)}",
        f"- 批注/标记总数：{sum(count_of(item) for item in results)}",
        f"- 读取失败：{len(errors)}",
        "",
        "## 文件索引",
        "",
        "| 文件 | 页数 | 批注/标记 | 其中有文字批注 | 状态 |",
        "|---|---:|---:|---:|---|",
    ]
    for item in results:
        name = str(Path(item["file"]).relative_to(root)) if item["file"] else ""
        notes = item.get("comments_with_notes", item.get("annotations_with_notes", 0))
        status = item.get("error", "正常")
        escaped_name = name.replace("|", "\\|")
        escaped_status = status.replace("|", "\\|")
        lines.append(
            f"| {escaped_name} | {item.get('pages', '-')} | {count_of(item)} | {notes} | {escaped_status} |"
        )
    for item in annotated:
        name = str(Path(item["file"]).relative_to(root))
        lines += ["", f"## {name}", ""]
        for annotation in annotations_of(item):
            location = f"第 {annotation['page']} 页" if item["kind"] == "pdf" else f"评论 {annotation['id']}"
            kind = annotation.get("type", "Word 评论")
            lines.append(f"### {location} · {kind}")
            if annotation.get("author"):
                lines.append(f"- 作者：{annotation['author']}")
            if annotation.get("resolved"):
                lines.append("- 状态：已解决")
            if annotation.get("content"):
                lines += ["- 批注内容：", "", quote(annotation["content"])]
            if annotation.get("selected_text"):
                lines += ["- 标记原文：", "", quote(annotation["selected_text"])]
            elif item["kind"] == "docx" and annotation.get("contexts"):
                context = annotation["contexts"][0].get("text", "")
                if context:
                    lines += ["- 所在段落：", "", quote(context)]
            lines.append("")
    if errors:
        lines += ["## 读取失败", ""]
        for item in errors:
            lines.append(f"- {Path(item['file']).relative_to(root)}：{item['error']}")
    return "\n".join(lines).rstrip() + "\n"


def quote(text: str) -> str:
    return "\n".join("> " + line for line in text.splitlines())


def safe_output_path(base: Path, source: Path, root: Path, suffix: str) -> Path:
    relative = source.relative_to(root) if source != root else Path(source.name)
    return (base / relative).with_suffix(base.suffix + suffix)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="A DOCX/PDF file or a directory to scan recursively")
    parser.add_argument("--out", type=Path, help="Output directory for manifest.json, annotations.md and optional text")
    parser.add_argument("--text", action="store_true", help="Also extract full document text")
    args = parser.parse_args()
    target = args.target.absolute()
    root = target if target.is_dir() else target.parent
    paths = (
        sorted(
            (p for p in target.rglob("*") if p.suffix.lower() in {".docx", ".pdf"} and not p.name.startswith("~$")),
            key=str,
        )
        if target.is_dir()
        else [target]
    )
    results: list[dict[str, Any]] = []
    for index, path in enumerate(paths, 1):
        print(f"[{index}/{len(paths)}] {path.relative_to(root)}", file=sys.stderr, flush=True)
        results.append(read_document(path, args.text))

    if args.out:
        out = args.out.absolute()
        out.mkdir(parents=True, exist_ok=True)
        manifest: list[dict[str, Any]] = []
        for item in results:
            item = dict(item)
            if "text" in item:
                text_path = safe_output_path(out / "text", Path(item["file"]), root, ".txt")
                text_path.parent.mkdir(parents=True, exist_ok=True)
                text_path.write_text(item.pop("text"), encoding="utf-8")
                item["text_file"] = str(text_path.relative_to(out))
            item["file"] = str(Path(item["file"]).relative_to(root))
            manifest.append(item)
        # markdown_report needs source paths for labels; pass original results here.
        (out / "annotations.md").write_text(markdown_report(results, root), encoding="utf-8")
        (out / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(str(out / "annotations.md"))
    else:
        print(json.dumps(results[0] if len(results) == 1 else results, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
