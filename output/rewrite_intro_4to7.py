"""导论四至七节重写（增量）：三条路径、列维纳斯、神圣经验、结语、方法与结构。"""
import copy
import shutil
import zipfile

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def q(t):
    return "{%s}%s" % (W, t)


SRC = "deliverables/论文初稿.docx"
TMP = "output/_tmp_intro.docx"

BODY = "164"
H2 = "4"

CONTENT = [
    ("h2", "四、布朗肖与现象学"),
    ("p", "围绕布朗肖与现象学的关系，已有研究大致沿三条路径展开。三条路径的分歧看似在方法，实际在入口：从死亡进入，从还原进入，还是从神圣进入，决定了他与现象学的关系被写成什么。"),
    ("p", "第一条从有限性出发。克里切利把布朗肖的死亡与海德格尔的向死而在对置：海德格尔的死亡是本己的、无所关联的、不可逾越的可能性，是此在最极端的“能”；布朗肖的死亡则是人既不能经验、也不能完成的事件，克里切利称之为“不能死的经验”，并借列维纳斯的表述称之为“可能性的不可能性”。{{300}} 他由此把布朗肖的写作读作对有限性的极端思考。这一读法把布朗肖从文学趣味中拉回哲学传统，它的限度也在这里：死亡是克里切利的入口，语言才是布朗肖的入口。布朗肖不从人如何面对死写起，他从“说”如何使所说的东西缺席写起。"),
    ("p", "第二条从现象学内部出发。拉奇把这种书写称为“对还原的还原”：还原不止指向自然态度中的对象，还指向执行还原的意识本身；吴博把它描述为一门关于不显现之物的现象学；奥布里格维奇则把文学经验定位于意向性无法栖居之处。{{301}} 三者都比“布朗肖反对现象学”更接近实情。困难在于，“激进化”“翻转”“边界”这些词都保留着一个仍在还原的主体：还原可以被推向执行者，却总要有一个人被推向。执行者与还原的场所一并撤走之后，这些词就失去了主语，现象也不再有人承担。"),
    ("p", "前两条路径因此停在同一个问题上：布朗肖是否属于现象学。肯定的一侧以“激进化”“翻转”“边界”维持连续性，否定的一侧以“决裂”维持陌异性。前者保住了方法，却保住了本应被撤走的主体；后者保住了陌异，却把结论当成了起点。"),
    ("p", "第三条不问归属，问来历。哈特不再考察文学经验在形式上所占的位置，转而追溯它所使用的语汇。他把布朗肖的外部读作“无神圣的神圣”：上帝的缺席并未取消神圣，神圣以非位格的、不可通达的方式继续在场。{{302}} 哈特注意到，布朗肖与奥托一样，把神圣从启示信仰中分离出来，区别在于他又把信仰放回人与人的关系之中；用哈特自己的话说，布朗肖要保留神圣而离开宗教，其立场可以“the sacred without the sacred”命名。{{303}} 名称已经有了，来历还没有。"),
    ("p", "哈特本人拒绝把布朗肖读成否定神学家：“希望在布朗肖那里找到一种否定神学，一种与基督教的或犹太的上帝之间的迂回接近，将是不诚实的。”{{310}} 神圣在布朗肖那里没有教义的内容，它只是外部在宗教语汇中留下的痕迹。第三章因此只追溯这组语汇的来历，不指认一种隐匿的信仰。"),
    ("p", "三条路径处理的是归属；同一个问题还有一个更切近的形态，它不发生在评论者与文本之间，而发生在两个现象学家之间。列维纳斯与布朗肖的对话持续了半个世纪。"),

    ("h2", "五、外部与伦理：布朗肖与列维纳斯"),
    ("p", "布朗肖与列维纳斯1925年在斯特拉斯堡相识，此后交往直至1995年列维纳斯去世。{{311}} 这段友谊并不建立在一致之上。希尔说，他们“一致的基础必然同时是分歧的基础”（the ground of their accord is also necessarily a ground of discord）。"),
    ("p", "二人共享的起点是 il y a。列维纳斯在《从存在到存在者》中设想：当一切存在者、一切对象、一切意义都退场之后，留下的并不是纯粹的虚无，而是“有”这一事实本身，一种无人称的、无所不在的实存，没有主体，也没有对象。{{312}} 失眠是它的日常形态：人不会因为对象的消失而进入安宁的虚无，反而被一种无法摆脱的“有”占据。"),
    ("p", "布朗肖接受了这个命题，却把它放在另一个方向上。在《我们的秘密伙伴》中回顾这段思想关系时，他把 il y a 与自己的中性、外部并置。{{313}} 对列维纳斯而言，il y a 是一个必须越过的起点：主体通过实显从匿名的实存中挣得一个位置，再通过他人走出自身。对布朗肖而言，il y a 不是起点，而是终点；文学不越过它，文学停留在其中。"),
    ("p", "分歧由此落在一点上：外部究竟归属于他人，还是他人归属于外部。在列维纳斯看来，一个不朝向他人敞开的外部只是内部的深入，是一条无路可出的路；它取消了世界的光，却没有因此抵达别处，只是把主体囚禁在自身的匿名之中。{{314}} 在这样的外部里，没有人为任何事负责，也没有人能够向另一个人说话。真正的超越必须经由他人，只有面孔才是不被总体化的存在者。"),
    ("p", "布朗肖并不否认他人，他质疑的是“他人”这个范畴的稳定性。把人的他异性固定为“他人”，就已经把它放进了一个规定之中，而规定总是总体化的工作。中性所做的，是让这种他异性保持在未定之中：它不给他人一个名字，也不给外部一个位置。希尔对这一关系的描述是：“dedicates his text to the impossibility of remaining faithful to Levinas, which is Blanchot’s way of remaining faithful to Levinas.”（他把自己的文本献给对列维纳斯保持忠诚的不可能性，而这正是布朗肖忠于列维纳斯的方式。）{{315}}"),
    ("p", "分歧不能被调和，也不必被调和。它标出的是外部的两个方向：一个朝向神圣，一个朝向他人。本文不在两者之间裁决。裁决需要一个高于两者的位置，而外部所撤除的，正是这样的位置。"),

    ("h2", "六、神圣经验：一段可追溯的历史"),
    ("p", "“神圣”在布朗肖那里不是随手挪用的形容词。他所使用的那组词——禁令、不可见者、无神的神圣——在成为他的词之前，已经在另一条线上被使用过。"),
    ("p", "这一亲缘并非后人的比附。《黑暗托马》的批注里，巴塔耶已经指出，这部小说中“新神学”的问题“紧迫地存在，尽管始终隐藏”，而这种神学“只以未知为对象”。{{304}} 布朗肖的文本本身也反复出现西奈的禁令、不可造像、拉撒路、俄耳甫斯的回头。它们指向同一个位置：神不能被观看，而书写是一种看的方式。"),
    ("p", "这条线可以追溯，方向也一致：神圣被逐步剥去位格，却没有被剥去严格性。费尔巴哈把宗教经验解释为人的投射，神是人的本质的异化，人把自己最好的属性让渡给一个想象中的存在者；这一解释取消了神的实在性，却把神圣留在了人的经验里。卡尔·巴特从另一侧推进同一步骤：在绝对否定性上重建人与神的连接是可能的，代价是神不再是投射所能容纳的那种神。卡斯培在梳理这场争论时指出，现代语境中的上帝观念正是在这两重压力下成形，既不能退回投射，也不能停在纯粹的否定。{{306}}"),
    ("p", "约纳斯从现象学一侧为这条线划出界限。他指出，神性之物一旦依照信仰进入内在动力的敞开状态，现象学便不再有发言的余地。神圣经验不是意向性的对象，它不能被充实，也不能被还原为意识的相关项；现象学在它面前遇到的不是方法的困难，而是方法的尽头。{{307}}"),
    ("p", "奥托给这段历史一个结构。神圣首先是令人战栗者（tremendum），是完全他者；它在人身上唤起受造感，使人同时在自身面前感到渺小与被占据。这一结构没有位格，没有启示，只有压迫性的临在。{{308}} 它与 il y a 的恐怖同构：两者都不对谁说话。"),
    ("p", "哈特由此把布朗肖的神圣命名为“无神圣的神圣”：神圣失去了位格，却没有失去它的严格性。{{309}}"),
    ("p", "这条线索回答的不是布朗肖的教派归属，而是外部的来历：外部之所以是外部，因为它是被禁止观看者的位置；中性之所以是中性，因为它撤除了人与神圣之间的位格关系。追认这一来历，并不证明他的写作来自宗教。它只说明，他所使用的那组词在成为他的词之前，已经在另一条线上被使用过；而那条线在失去位格之后，仍然保持着它的严格性。"),

    ("h2", "七、结语：外部的两面"),
    ("p", "至此，外部显出了它的两面。一面朝向神圣：它是被禁止观看者的位置，是西奈的禁令，是不可造像。另一面朝向他人：它是面孔，是“汝勿杀”，是一个不能被总体化的存在者。"),
    ("p", "这两面并不构成一个体系。布朗肖没有把它们综合起来，也没有在两者之间安排等级。他所做的，是把语言推到它不能再说的那一处，并在那里继续写。"),
    ("p", "“文学现象学”由此获得确切含义。它不用现象学解释文学，也不把文学当作现象学的例证；它是文学经验自身所具有的还原性，以及这一还原在语言中遭遇的界限。布朗肖把还原推到了执行者身上：还原必须把先验意识本身也还原掉，才能遇到自己的界限。执行者消失之后，书写仍在继续；他所描述的，正是现象学在语言中遇见自身的那一刻。"),
    ("p", "本文最后要回答的，是布朗肖的位置。这个位置不宜问成“哲学还是神学”：这样的问法预设了一个可以归属的框架，而外部的全部含义在于，这样的框架没有它的位置。他没有为哲学增添一个对象，也没有为神学增添一种启示；他写下的，是语言在触及自身界限时留下的痕迹。"),
    ("p", "彻底还原的不可能性因此不属于现象学的缺陷，它属于语言的存在方式：执行还原的语言，永远不能被还原。文学，就是这一承认的名字。"),

    ("h2", "八、方法与结构"),
    ("p", "本文以文本细读为主，辅以概念谱系与比较。细读集中于《文学与死亡的权利》《文学空间》《无尽的对话》《灾异的书写》；谱系追踪还原、il y a、中性、外部在胡塞尔、海德格尔、萨特、梅洛-庞蒂、列维纳斯与布朗肖之间的流变。"),
    ("p", "第一章从“我能”出发。海德格尔的非对象化、萨特的词与物之分、梅洛-庞蒂的彻底还原的不可能性，各自在胡塞尔的意识之上打开一个豁口，又各自把豁口收回一个显现的场所。三者共同保留了一个“此”，而布朗肖要撤走的，正是这个“此”。"),
    ("p", "第二章进入布朗肖。《文学与死亡的权利》处理语言作为否定与谋杀，《文学空间》处理作品的存在方式与死亡的不可能性；第三节收束到外部与中性，标出还原的剩余。"),
    ("p", "第三章追问外部的来历。观看的禁令、否定神学的失败、哈特的“无神圣的神圣”，以及布朗肖与马里翁在语言上的分歧，共同构成这条谱系。"),
    ("p", "第四章转向他人。il y a 是布朗肖与列维纳斯共同的起点；中性与他人的分歧，把文学与伦理、两种超越分开。结论回到标题：现象与还原的极限意味着什么。"),
]

NOTES = {
    "311": "Leslie Hill, *Blanchot: Extreme Contemporary*, London: Routledge, 1997, p. 10.",
    "312": "Emmanuel Levinas, *De l’existence à l’existant*, Paris: Vrin, 1947; *Existence and Existents*, trans. Alphonso Lingis, The Hague: Nijhoff, 1978.",
    "313": "Maurice Blanchot, «Our Clandestine Companion», in *Political Writings, 1953–1993*, trans. Zakir Paul, New York: Fordham University Press, 2010, p. 151.",
    "314": "参见王嘉军：《从中性到他人：列维纳斯论布朗肖》，《文艺理论研究》2019年第4期，第156–161页。",
    "315": "Hill, *Blanchot: Extreme Contemporary*, p. 164.",
}

zin = zipfile.ZipFile(SRC)
names = zin.namelist()
data = {n: zin.read(n) for n in names}
zin.close()

doc = etree.fromstring(data["word/document.xml"])
body = doc.find(q("body"))
children = list(body)


def ptext(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


# 定位替换区间：从「四、布朗肖与现象学」标题到「第一章」标题之前
start = end = None
for i, el in enumerate(children):
    if el.tag != q("p"):
        continue
    t = ptext(el)
    if t.strip() == "四、布朗肖与现象学" and start is None:
        start = i
    elif start is not None and t.startswith("第一章"):
        end = i
        break
if start is None or end is None:
    raise SystemExit("range not found")


def mk_run(text):
    r = etree.Element(q("r"))
    rp = etree.SubElement(r, q("rPr"))
    etree.SubElement(rp, q("rFonts")).set(q("hint"), "eastAsia")
    t = etree.SubElement(r, q("t"))
    t.set(XML_SPACE, "preserve")
    t.text = text
    return r


def mk_fnref(nid):
    r = etree.Element(q("r"))
    rp = etree.SubElement(r, q("rPr"))
    etree.SubElement(rp, q("rStyle")).set(q("val"), "167")
    etree.SubElement(r, q("footnoteReference")).set(q("id"), nid)
    return r


def mk_para(kind, text):
    p = etree.Element(q("p"))
    ppr = etree.SubElement(p, q("pPr"))
    etree.SubElement(ppr, q("pStyle")).set(q("val"), H2 if kind == "h2" else BODY)
    if kind == "h2":
        p.append(mk_run(text))
        return p
    pos = 0
    while True:
        j = text.find("{{", pos)
        if j < 0:
            if text[pos:]:
                p.append(mk_run(text[pos:]))
            break
        k = text.find("}}", j)
        if text[pos:j]:
            p.append(mk_run(text[pos:j]))
        p.append(mk_fnref(text[j + 2 : k]))
        pos = k + 2
    return p


new_elems = [mk_para(k, t) for k, t in CONTENT]
for el in children[start:end]:
    body.remove(el)
anchor = children[end]
for el in new_elems:
    anchor.addprevious(el)

# 新脚注
fn = etree.fromstring(data["word/footnotes.xml"])
for nid in sorted(NOTES, key=int):
    n = etree.SubElement(fn, q("footnote"))
    n.set(q("id"), nid)
    p_ = etree.SubElement(n, q("p"))
    ppr = etree.SubElement(p_, q("pPr"))
    etree.SubElement(ppr, q("pStyle")).set(q("val"), "166")
    r = etree.SubElement(p_, q("r"))
    rp = etree.SubElement(r, q("rPr"))
    etree.SubElement(rp, q("rStyle")).set(q("val"), "167")
    etree.SubElement(r, q("footnoteRef"))
    r2 = etree.SubElement(p_, q("r"))
    t = etree.SubElement(r2, q("t"))
    t.set(XML_SPACE, "preserve")
    t.text = NOTES[nid]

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
print("replaced", end - start, "paras with", len(new_elems))
