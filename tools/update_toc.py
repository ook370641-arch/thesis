"""按 material/toc_pages.json 更新 docx 中静态目录的页码。"""
import json
import re
import shutil

import docx

SRC = "deliverables/论文初稿.docx"
TMP = "output/_toc_tmp.docx"

pages = json.load(open("material/toc_pages.json"))
d = docx.Document(SRC)

changed = 0
missing = []
for p in d.paragraphs:
    st = p.style.name.lower()
    is_toc = "toc" in st or (
        p._p.pPr is not None
        and p._p.pPr.pStyle is not None
        and p._p.pPr.pStyle.val in ("168", "169")
    )
    if not is_toc:
        continue
    txt = p.text.strip()
    m = re.search(r"(\d+)\s*$", txt)
    if not m:
        continue
    title = re.sub(r"[.…\s]+$", "", txt[: m.start()].strip())
    if title not in pages:
        missing.append(title)
        continue
    want = pages[title]
    if int(m.group(1)) == want:
        continue
    # 页码在最后一个含数字的 run 里
    for r in reversed(p.runs):
        if re.search(r"\d", r.text):
            r.text = re.sub(r"\d+", str(want), r.text)
            break
    changed += 1

d.save(TMP)
shutil.move(TMP, SRC)
print("toc updated:", changed, "missing:", len(missing))
