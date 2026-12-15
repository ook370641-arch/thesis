"""补一处脚注：王嘉军条改为参见，明示转述。"""
import zipfile
import shutil

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def q(t):
    return "{%s}%s" % (W, t)


SRC = "deliverables/论文初稿.docx"
TMP = "output/_tmp2.docx"

zin = zipfile.ZipFile(SRC)
names = zin.namelist()
data = {n: zin.read(n) for n in names}
zin.close()

fn = etree.fromstring(data["word/footnotes.xml"])
done = False
for f in fn.findall(q("footnote")):
    if f.get(q("id")) == "107":
        truns = [
            r
            for r in f.iter(q("r"))
            if r.find(q("footnoteRef")) is None and r.find(q("t")) is not None
        ]
        t = truns[0].find(q("t"))
        t.text = "参见同上书，第164–166页。"
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        for r in truns[1:]:
            r.getparent().remove(r)
        done = True
if not done:
    raise SystemExit("note 107 not found")

data["word/footnotes.xml"] = etree.tostring(
    fn, xml_declaration=True, encoding="UTF-8", standalone=True
)
with zipfile.ZipFile(TMP, "w", zipfile.ZIP_DEFLATED) as z:
    for n in names:
        z.writestr(n, data[n])
shutil.move(TMP, SRC)
print("ok")
