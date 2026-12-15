"""目录增一条并重编号（四至八节），页码留待 measure_toc 回填。"""
import copy
import shutil
import zipfile

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def q(t):
    return "{%s}%s" % (W, t)


SRC = "deliverables/论文初稿.docx"
TMP = "output/_tmp_toc.docx"

zin = zipfile.ZipFile(SRC)
names = zin.namelist()
data = {n: zin.read(n) for n in names}
zin.close()
doc = etree.fromstring(data["word/document.xml"])
body = doc.find(q("body"))


def ptext(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


def find(prefix):
    for el in body.findall(q("p")):
        if ptext(el).strip().startswith(prefix):
            return el
    raise SystemExit("missing " + prefix)


def set_title(p, title):
    runs = p.findall(q("r"))
    t = runs[0].find(q("t"))
    t.text = title
    t.set(XML_SPACE, "preserve")


set_title(find("七、方法与结构"), "八、方法与结构")
set_title(find("六、结语：外部的两面"), "七、结语：外部的两面")

src = find("五、神圣经验：一段可追溯的历史")
new = copy.deepcopy(src)
set_title(new, "六、神圣经验：一段可追溯的历史")
src.addnext(new)
set_title(src, "五、外部与伦理：布朗肖与列维纳斯")

data["word/document.xml"] = etree.tostring(
    doc, xml_declaration=True, encoding="UTF-8", standalone=True
)
with zipfile.ZipFile(TMP, "w", zipfile.ZIP_DEFLATED) as z:
    for nm in names:
        z.writestr(nm, data[nm])
shutil.move(TMP, SRC)
print("toc ok")
