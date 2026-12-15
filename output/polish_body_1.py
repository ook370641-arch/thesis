"""正文少数段落减法：合并「不是……而是……」连用、去掉写作过程口吻。"""
import shutil
import zipfile

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def q(t):
    return "{%s}%s" % (W, t)


SRC = "deliverables/论文初稿.docx"
TMP = "output/_tmp_pol.docx"

EDITS = [
    (
        "外部不是充溢，而是匮乏；不是召唤，而是禁令。",
        "匮乏与禁令，是他留给这个位置的两个名字。",
    ),
    (
        "一个把不可见者说成召唤，一个把不可见者说成禁令。",
        "",
    ),
    (
        "本章不打算复述列维纳斯的伦理学，而是围绕三个交叉点展开：",
        "本章不复述列维纳斯的伦理学，只围绕三个交叉点展开：",
    ),
    (
        "这三节合起来，将回答本文的立场问题：布朗肖究竟站在哲学还是神学一边。",
        "三节合起来，将回到本文的立场问题。",
    ),
    (
        "人并不能因此进入虚无，而是被一种无处不在的“有”所占据",
        "人并不能因此进入虚无，反而被一种无处不在的“有”所占据",
    ),
    (
        "恐惧的对象不是某个东西，而是“有”本身；不是黑暗中的怪物，而是黑暗的存在。",
        "恐惧在这里没有对象：令人恐惧的不是黑暗中的某个东西，而是黑暗本身。",
    ),
    (
        "这些关系都不是认识关系，而是生命与它的环境之间的交换",
        "这些关系属于生命与环境的交换，而非认识",
    ),
    (
        "不是我们凝视黑夜，而是我们遭到黑夜的凝视；不是我们在黑暗中保持自身，而是黑暗把我们的自身取走。",
        "凝视的方向随之颠倒：黑夜注视我们，把我们的自身取走。",
    ),
]

zin = zipfile.ZipFile(SRC)
names = zin.namelist()
data = {n: zin.read(n) for n in names}
zin.close()
doc = etree.fromstring(data["word/document.xml"])

done = 0
for old, new in EDITS:
    hit = False
    for t in doc.iter(q("t")):
        if t.text and old in t.text:
            t.text = t.text.replace(old, new)
            t.set(XML_SPACE, "preserve")
            hit = True
            done += 1
            break
    if not hit:
        raise SystemExit("not found: " + old[:30])

data["word/document.xml"] = etree.tostring(
    doc, xml_declaration=True, encoding="UTF-8", standalone=True
)
with zipfile.ZipFile(TMP, "w", zipfile.ZIP_DEFLATED) as z:
    for nm in names:
        z.writestr(nm, data[nm])
shutil.move(TMP, SRC)
print("edits", done)
