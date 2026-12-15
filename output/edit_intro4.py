"""导论第四节补一段（哈特否认“否定神学”读法），并修摘要笔误。"""
import copy
import zipfile
import shutil

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def q(t):
    return "{%s}%s" % (W, t)


SRC = "deliverables/论文初稿.docx"
TMP = "output/_tmp3.docx"

zin = zipfile.ZipFile(SRC)
names = zin.namelist()
data = {n: zin.read(n) for n in names}
zin.close()

doc = etree.fromstring(data["word/document.xml"])
body = doc.find(q("body"))
paras = list(body.findall(q("p")))


def ptext(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


# 1) 摘要笔误「中性、与夜与 il y a」->「中性、夜与 il y a」：删掉多余的「与」run
fixed = 0
for p in paras:
    ts = list(p.iter(q("t")))
    for k, t in enumerate(ts):
        if t.text == "与" and k > 0 and (ts[k - 1].text or "").endswith("中性、"):
            t.getparent().getparent().remove(t.getparent())
            fixed += 1
            break
if not fixed:
    raise SystemExit("摘要笔误未找到")

# 2) 在「名称已经有了，来历还没有。」之后插入一段
anchor = None
for p in paras:
    if "名称已经有了，来历还没有。" in ptext(p):
        anchor = p
        break
if anchor is None:
    raise SystemExit("anchor not found")

newp = etree.Element(q("p"))
pPr = anchor.find(q("pPr"))
if pPr is not None:
    newp.append(copy.deepcopy(pPr))

r1 = etree.SubElement(newp, q("r"))
rp = etree.SubElement(r1, q("rPr"))
etree.SubElement(rp, q("rFonts")).set(q("hint"), "eastAsia")
t1 = etree.SubElement(r1, q("t"))
t1.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
t1.text = (
    "这里需要一点克制。把布朗肖径直读成否定神学家，是这个题目下最省力的做法；"
    "哈特本人恰恰拒绝这一读法：“希望在布朗肖那里找到一种否定神学，"
    "一种与基督教的或犹太的上帝之间的迂回接近，将是不诚实的。”"
)

r2 = etree.SubElement(newp, q("r"))
rp2 = etree.SubElement(r2, q("rPr"))
etree.SubElement(rp2, q("rStyle")).set(q("val"), "167")
ref = etree.SubElement(r2, q("footnoteReference"))
ref.set(q("id"), "310")

anchor.addnext(newp)

# 3) 新增脚注定义 310
fn = etree.fromstring(data["word/footnotes.xml"])
n = etree.SubElement(fn, q("footnote"))
n.set(q("id"), "310")
np_ = etree.SubElement(n, q("p"))
nppr = etree.SubElement(np_, q("pPr"))
etree.SubElement(nppr, q("pStyle")).set(q("val"), "166")
nr = etree.SubElement(np_, q("r"))
nrp = etree.SubElement(nr, q("rPr"))
etree.SubElement(nrp, q("rStyle")).set(q("val"), "167")
etree.SubElement(nr, q("footnoteRef"))
nr2 = etree.SubElement(np_, q("r"))
nt = etree.SubElement(nr2, q("t"))
nt.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
nt.text = (
    "Kevin Hart, *The Dark Gaze: Maurice Blanchot and the Sacred*, "
    "Chicago: University of Chicago Press, 2004, p. 230."
)

data["word/document.xml"] = etree.tostring(
    doc, xml_declaration=True, encoding="UTF-8", standalone=True
)
data["word/footnotes.xml"] = etree.tostring(
    fn, xml_declaration=True, encoding="UTF-8", standalone=True
)

with zipfile.ZipFile(TMP, "w", zipfile.ZIP_DEFLATED) as z:
    for nm in names:
        z.writestr(nm, data[nm])
shutil.move(TMP, SRC)
print("ok")
