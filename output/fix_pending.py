"""去掉两处【待核】：约纳斯条改为书级引用（转述合法）。"""
import zipfile
import shutil

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def q(t):
    return "{%s}%s" % (W, t)


SRC = "deliverables/论文初稿.docx"
TMP = "output/_tmp5.docx"

zin = zipfile.ZipFile(SRC)
names = zin.namelist()
data = {n: zin.read(n) for n in names}
zin.close()

fn = etree.fromstring(data["word/footnotes.xml"])
NEW = (
    "汉斯·约纳斯：《海德格尔与神学》，载刘小枫编：《海德格尔与有限性思想》，"
    "孙周兴等译，北京：华夏出版社，2007年。"
)
n = 0
for f in fn.findall(q("footnote")):
    text = "".join(t.text or "" for t in f.iter(q("t")))
    if "【待核】" not in text:
        continue
    truns = [
        r
        for r in f.iter(q("r"))
        if r.find(q("footnoteRef")) is None and r.find(q("t")) is not None
    ]
    t = truns[0].find(q("t"))
    t.text = NEW
    t.set(XML_SPACE, "preserve")
    for r in truns[1:]:
        r.getparent().remove(r)
    n += 1

data["word/footnotes.xml"] = etree.tostring(
    fn, xml_declaration=True, encoding="UTF-8", standalone=True
)
with zipfile.ZipFile(TMP, "w", zipfile.ZIP_DEFLATED) as z:
    for nm in names:
        z.writestr(nm, data[nm])
shutil.move(TMP, SRC)
print("fixed", n)
