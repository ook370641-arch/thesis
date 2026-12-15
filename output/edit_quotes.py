"""补引号 + 修正页码定位。增量修改 deliverables/论文初稿.docx，不重建。"""
import zipfile
import shutil

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def q(t):
    return "{%s}%s" % (W, t)


SRC = "deliverables/论文初稿.docx"
TMP = "output/_tmp.docx"

zin = zipfile.ZipFile(SRC)
names = zin.namelist()
data = {n: zin.read(n) for n in names}
zin.close()

doc = etree.fromstring(data["word/document.xml"])
body = doc.find(q("body"))
paras = list(body.findall(q("p")))


def ptext(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


def set_text(p, new):
    truns = [
        r
        for r in p.iter(q("r"))
        if r.find(q("footnoteReference")) is None and r.find(q("t")) is not None
    ]
    if not truns:
        raise SystemExit("no text run")
    t = truns[0].find(q("t"))
    t.text = new
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    for r in truns[1:]:
        r.getparent().remove(r)


def wrap(idx):
    p = paras[idx]
    txt = ptext(p).strip().replace("“", "‘").replace("”", "’")
    set_text(p, "“" + txt + "”")


for i in (190, 193, 197, 203, 216, 222, 227, 320):
    wrap(i)

p = paras[148]
txt = ptext(p)
k = txt.index("反思并不是从世界撤回")
head = txt[:k]
tail = txt[k:].strip().replace("“", "‘").replace("”", "’")
set_text(p, head + "“" + tail + "”")

p = paras[314]
txt = ptext(p)
old = "包含着对于他者或朋友的绝对尊重，对于他者之优先性的绝对承认"
if old not in txt:
    raise SystemExit("MISS 314")
set_text(p, txt.replace(old, "“" + old + "”"))


def patch(idx, old, new):
    p = paras[idx]
    txt = ptext(p)
    if old not in txt:
        raise SystemExit("MISS idx %d: %s" % (idx, old[:30]))
    set_text(p, txt.replace(old, new))


patch(
    65,
    "死亡则是这种能力最本己、无所关联、不可逾越的可能性。",
    "死亡则是这种能力“最本己的、无所关联的、不可逾越的可能性”。",
)
patch(
    72,
    "散文家把词当作符号，词在指向对象时应当消失；",
    "散文家把词当作符号：散文“在本质上是功利的”，词在指向对象时应当消失；",
)
patch(
    84,
    "布朗肖的死亡则是我活着时不能经验、我死后也不再能够完成的事件。",
    "布朗肖的死亡则是“不能死的经验”，是“在列维纳斯意义上的可能性的不可能性”。",
)

fn = etree.fromstring(data["word/footnotes.xml"])


def set_note(fid, new):
    for f in fn.findall(q("footnote")):
        if f.get(q("id")) == str(fid):
            truns = [
                r
                for r in f.iter(q("r"))
                if r.find(q("footnoteRef")) is None and r.find(q("t")) is not None
            ]
            if not truns:
                raise SystemExit("no run in note %s" % fid)
            t = truns[0].find(q("t"))
            t.text = new
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            for r in truns[1:]:
                r.getparent().remove(r)
            return
    raise SystemExit("note %s not found" % fid)


set_note(
    2,
    "Martin Heidegger, *Sein und Zeit*, Tübingen: Niemeyer, 1927, §§9, 50–53；"
    "关于“不可能性的可能性”，参见 Simon Critchley, *Very Little… Almost Nothing: "
    "Death, Philosophy, Literature*, 2nd ed., London: Routledge, 2004, pp. 78–81。",
)
set_note(
    6,
    "Jean-Paul Sartre, *What Is Literature?*, trans. Bernard Frechtman, "
    "London: Methuen, 1950, pp. 5–13.",
)
set_note(
    300,
    "Simon Critchley, *Very Little… Almost Nothing: Death, Philosophy, Literature*, "
    "2nd ed., London: Routledge, 2004, pp. 77–85。",
)
set_note(
    52,
    "Leslie Hill, *Blanchot: Extreme Contemporary*, London: Routledge, 1997, "
    "ch. 4, “The (Im)possibility of Literature”.",
)
set_note(
    306,
    "费尔巴哈与巴特的相关论述，参见卡斯培：《现代语境的上帝观念》，罗选名译，"
    "上海：华东师范大学出版社，2008年。",
)
set_note(
    91,
    "费尔巴哈的相关论述，参见卡斯培：《现代语境的上帝观念》，罗选名译，"
    "上海：华东师范大学出版社，2008年。",
)
set_note(93, "参见同上书。")
set_note(
    80,
    "Maurice Blanchot, *The Space of Literature*, trans. Ann Smock, "
    "Lincoln: University of Nebraska Press, 1982, pp. 22–26. "
    "中译参见顾嘉琛译《文学空间》，北京：商务印书馆，2003年。",
)
set_note(
    81,
    "参见 Maurice Blanchot, *The Space of Literature*, trans. Ann Smock, "
    "Lincoln: University of Nebraska Press, 1982, “Inspiration” 一章，论“另一种夜”。",
)
set_note(
    82,
    "参见 Maurice Blanchot, *L’Entretien infini*, Paris: Gallimard, 1969；"
    "*The Space of Literature*, “The Essential Solitude” 一章。",
)
set_note(
    83,
    "Emmanuel Levinas, *Existence and Existents*, trans. Alphonso Lingis, "
    "The Hague: Nijhoff, 1978；关于“另一种夜”，参见 Maurice Blanchot, "
    "*The Space of Literature*, “Inspiration” 一章。",
)

data["word/document.xml"] = etree.tostring(
    doc, xml_declaration=True, encoding="UTF-8", standalone=True
)
data["word/footnotes.xml"] = etree.tostring(
    fn, xml_declaration=True, encoding="UTF-8", standalone=True
)

with zipfile.ZipFile(TMP, "w", zipfile.ZIP_DEFLATED) as z:
    for n in names:
        z.writestr(n, data[n])
shutil.move(TMP, SRC)
print("patched ok")
