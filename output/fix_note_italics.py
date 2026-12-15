"""把脚注里字面的 *...* 还原为真正的斜体 run。"""
import zipfile
import shutil

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def q(t):
    return "{%s}%s" % (W, t)


SRC = "deliverables/论文初稿.docx"
TMP = "output/_tmp4.docx"

zin = zipfile.ZipFile(SRC)
names = zin.namelist()
data = {n: zin.read(n) for n in names}
zin.close()

fn = etree.fromstring(data["word/footnotes.xml"])

fixed = 0
for f in fn.findall(q("footnote")):
    ps = f.findall(q("p"))
    if not ps:
        continue
    p = ps[0]
    runs = [r for r in p.findall(q("r"))]
    txt_runs = [r for r in runs if r.find(q("t")) is not None]
    text = "".join(t.text or "" for r in txt_runs for t in r.findall(q("t")))
    if "*" not in text:
        continue
    for r in txt_runs:
        p.remove(r)
    parts = text.split("*")
    for k, seg in enumerate(parts):
        if not seg:
            continue
        r = etree.SubElement(p, q("r"))
        rp = etree.SubElement(r, q("rPr"))
        if k % 2 == 1:
            etree.SubElement(rp, q("i"))
            etree.SubElement(rp, q("iCs"))
        t = etree.SubElement(r, q("t"))
        t.set(XML_SPACE, "preserve")
        t.text = seg
    fixed += 1

data["word/footnotes.xml"] = etree.tostring(
    fn, xml_declaration=True, encoding="UTF-8", standalone=True
)
with zipfile.ZipFile(TMP, "w", zipfile.ZIP_DEFLATED) as z:
    for n in names:
        z.writestr(n, data[n])
shutil.move(TMP, SRC)
print("notes fixed:", fixed)
