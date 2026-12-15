"""把脚注里字面的 *书名* 还原为真斜体。"""
import copy
import shutil
import zipfile

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def q(t):
    return "{%s}%s" % (W, t)


SRC = "deliverables/论文初稿.docx"
TMP = "output/_tmp_it.docx"

zin = zipfile.ZipFile(SRC)
names = zin.namelist()
data = {n: zin.read(n) for n in names}
zin.close()

fn = etree.fromstring(data["word/footnotes.xml"])
n = 0
for run in list(fn.iter(q("r"))):
    t = run.find(q("t"))
    if t is None or not t.text or "*" not in t.text:
        continue
    text = t.text
    parts = text.split("*")
    # 奇数段为斜体
    new_runs = []
    for idx, seg in enumerate(parts):
        if not seg:
            continue
        r = etree.Element(q("r"))
        rpr = run.find(q("rPr"))
        if rpr is not None:
            rpr = copy.deepcopy(rpr)
            if idx % 2 == 1:
                etree.SubElement(rpr, q("i"))
            r.append(rpr)
        elif idx % 2 == 1:
            rpr = etree.SubElement(r, q("rPr"))
            etree.SubElement(rpr, q("i"))
        nt = etree.SubElement(r, q("t"))
        nt.set(XML_SPACE, "preserve")
        nt.text = seg
        new_runs.append(r)
    parent = run.getparent()
    pos = list(parent).index(run)
    parent.remove(run)
    for off, r in enumerate(new_runs):
        parent.insert(pos + off, r)
    n += 1

data["word/footnotes.xml"] = etree.tostring(
    fn, xml_declaration=True, encoding="UTF-8", standalone=True
)
with zipfile.ZipFile(TMP, "w", zipfile.ZIP_DEFLATED) as z:
    for nm in names:
        z.writestr(nm, data[nm])
shutil.move(TMP, SRC)
print("italicized runs:", n)
