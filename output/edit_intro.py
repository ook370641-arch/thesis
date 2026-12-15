"""One-off: replace 导论 四-七 in deliverables/论文初稿.docx.

Reads the source docx, replaces the paragraph block that starts at the
heading "四、两个缺口" and ends before the "第一章" heading, with the new
four-section structure, and appends the ten new footnotes (ids 300-309).
Old footnote definitions 13-22 that belonged to that block are removed.
"""
import copy
import re
import sys

from docx import Document
from docx.oxml.ns import qn
from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def q(tag):
    return "{%s}%s" % (W, tag)


SRC = "deliverables/论文初稿.docx"

TEXT = [
    ("h2", "四、布朗肖与现象学"),
    ("p", "围绕布朗肖与现象学的关系，现有研究大致形成三条路径，而三条路径的困难落在同一个地方。"),
    ("p", "第一条从有限性出发。克里切利把布朗肖的死亡与海德格尔的向死而在对置：海德格尔的死亡始终是我的死亡，是此在最本己、无所关联的可能性；布朗肖的死亡则是我活着时不能经验、我死后也不再能够完成的事件。他由此把布朗肖的写作读作对人之有限性的极端思考。[[300]] 这一读法的力量在于，它把布朗肖从文学趣味中拉出来，放回有限性的哲学传统；它的限度也在这里：死亡是克里切利的入口，布朗肖的入口不在此处。布朗肖的写作不从人如何面对死开始，它从语言如何言说开始。"),
    ("p", "第二条从现象学内部出发。拉奇的“对还原的还原”承认布朗肖仍在做还原的工作，只是把还原推到了执行者身上；吴博的“负现象学”把这一工作描述为一门关于不显现之物的现象学；奥布里格维奇则把文学经验锚定在意向性无法栖居之处。[[301]] 三者都比“布朗肖反对现象学”更接近实情。它们共同的困难在于，“激进化”“翻转”“边界”这些词都预设了一个仍在还原的主体：还原可以被推向执行者，却总要有一个谁在被推向。若还原连执行者与还原的场所一并撤走，这些词就失去了主语，“现象”也不再有人承担。"),
    ("p", "前两条路径因此停在同一个位置：它们都在回答“布朗肖是不是现象学家”。肯定的一侧用“激进化”“翻转”“边界”保住连续性，否定的一侧用“决裂”保住陌异性。两种回答各有依据，也各有代价：前者保留了方法，却保留了一个本应被撤走的主体；后者保住了陌异，却把结果当成了起点。"),
    ("p", "第三条路径换了一个方向。它不再考察文学经验在形式上所处的位置，转而追溯这一经验的历史源头。哈特从神圣出发，把布朗肖所谈及的外部读作“无神圣的神圣”：上帝之缺席并不取消神圣，神圣以中性的、非位格的、不可通达的方式继续临在。[[302]] 哈特注意到，布朗肖与奥托一样把神圣从启示信仰中分离出来，区别在于他又把信仰放回到人与人的关系之中；用哈特自己的话说，布朗肖要保留神圣而离开宗教，其立场可以用“the sacred without the sacred”来命名。[[303]] 名称已经有了，来历还没有。"),
    ("p", "这一读法并不依赖外部的比附。巴塔耶在《黑暗托马》的批注里已经指出，这部小说中“新神学”的问题“紧迫地存在，尽管始终隐藏”，而这种神学“只以未知为对象”。[[304]] 布朗肖的文本本身也反复出现西奈的禁令、不可造像、拉撒路、俄耳甫斯的回头。它们标出同一个位置：神不能被观看，而书写是一种看的方式。奥托在《论神圣》里把这种经验的核心称为“受造感”：在一种无从把握的权能面前，人同时感到自身的渺小与被占据。[[305]] 它与 il y a 的恐怖同构：两者都不对谁说话。"),
    ("p", "如果这一亲缘不是巧合，外部就不只是语言操作的剩余，它还带着一段可以追溯的宗教经验史。"),
    ("h2", "五、神圣经验：一段可追溯的历史"),
    ("p", "“神圣”不是可以随手挪用的形容词。它有一段可以被追溯的历史，而这段历史与布朗肖的语汇重叠得比通常承认的更多。"),
    ("p", "费尔巴哈把宗教经验解释为人的投射：神是人的本质的异化，人把自己最好的属性让渡给一个想象中的存在者。这一解释取消了神的实在性，却保留了神圣经验的位置，只是把它交还给人。巴特对自由派神学的批判从另一侧指向同一处：在绝对否定性上重建人与神的连接是可能的，代价是神不再是投射所能容纳的那种神。卡斯培在梳理这场争论时指出，现代语境中的上帝观念正是在这一双重压力下成形的：既不能退回投射，也不能停在纯粹的否定。[[306]]"),
    ("p", "约纳斯从现象学一侧为这条线索划出界限。他指出，神性之物一旦依照信仰进入内在动力的敞开状态，现象学便不再有发言的余地。神圣经验不是意向性的对象，它不能被充实，也不能被还原为意识的相关项；现象学在它面前遇到的不是方法的困难，而是方法的尽头。[[307]]"),
    ("p", "奥托的描述给这段历史一个结构性的收获。神圣首先是令人战栗者（tremendum），是完全他者；它在人身上唤起受造感，使人同时在自身面前感到渺小与被占据。这一结构没有位格，没有启示，只有压迫性的临在，与 il y a 的恐怖同构。[[308]]"),
    ("p", "哈特由此把布朗肖的神圣读作“无神圣的神圣”：神圣失去了位格，却没有失去它的严格性。[[309]]"),
    ("p", "这条线索回答的不是布朗肖的教派归属，而是外部的来历。外部之所以是外部，因为它是被禁止观看者的位置；中性之所以是中性，因为它撤除了人与神圣之间的位格关系；“无神圣的神圣”是这一撤除的准确名称。这里没有在两种现象学之间选择，也没有在上帝之死后的立场之间站队。神圣失去位格之后并没有失去严格性，外部正是在这一点上与它重合。"),
    ("h2", "六、结语：外部的两面"),
    ("p", "三条路径之中，前两条把外部安置在现象学的框架里：有限性的读法把它读成人的极限，现象学内部的读法把它读成方法的极限。第三条换了一个方向，把它移入神圣，读成位格的缺席。方向变了，安置的动作没有变：外部始终被当作一个可以放进某个框架的对象。"),
    ("p", "如果外部确实是语言在言说中留下的剩余，它就不能被这样安置。语言在说出“这个女人”时杀死了她，又让她以缺席的方式继续存在；作品在完成的一刻把作者排除在外，作者只能在另一种夜里守着那个尚未成形的东西；死亡在这里不再是可以承担的可能性，而成为一件永远无法完成的事。三件事说的是同一件事：有一个位置，说话的主体无法站上去，却始终被它吸引。布朗肖给这个位置起了许多名字，外部、中性、夜、il y a。名字越多，越说明它不是对象。"),
    ("p", "神圣经验提供的是这个位置的另一段历史。费尔巴哈把神交还给人，巴特在绝对否定性上重建连接而付出了位格的代价，奥托把神圣收窄为一种没有启示的战栗，哈特把这一收窄命名为“无神圣的神圣”。这条线索与布朗肖的语汇在同一处汇合：神不能被观看，而书写是一种看的方式。文学所面对的，从来就是这个位置；语言所无法还原的，也正是这个位置。"),
    ("p", "“文学现象学”由此获得它的确切含义。它不用现象学解释文学，也不把文学当作现象学的例证。它是文学经验自身所具有的还原性，以及这一还原在语言中遭遇的界限。布朗肖的写作把还原推到了执行者身上，又在执行者消失的地方继续书写；他所描述的，正是现象学在语言中遇见自身的那一瞬间。"),
    ("p", "这也决定了本文最后要回答的问题。哲学与神学的分界建立在“说”与“不被说”的对立上：哲学说存在者，神学说不可说者。布朗肖两边都不属于，因为他把不可说者放回了语言内部。神圣在他那里不再作为启示出现，而作为禁令；不再作为位格出现，而作为无人称的临在。他没有否定哲学，也没有成为神学家；他让两者在语言这一极限上互相抵消。"),
    ("h2", "七、方法与结构"),
    ("p", "本文以文本细读为主，辅以概念谱系与比较。细读以《文学与死亡的权利》《文学空间》《无尽的对话》《灾异的书写》为核心；谱系追踪还原、il y a、中性、外部在胡塞尔、海德格尔、萨特、梅洛-庞蒂、列维纳斯与布朗肖之间的流变。"),
    ("p", "四章依次推进，每章把一个问题交给下一章。"),
    ("p", "第一章从“我能”出发，经过海德格尔的非对象化、萨特的词—物之分、梅洛-庞蒂的彻底还原的不可能性，标出三者共同保留的“此”。章末的问题是：如果这个“此”也被撤走，还剩下什么。"),
    ("p", "第二章进入布朗肖。《文学与死亡的权利》处理语言作为否定与谋杀，《文学空间》处理作品的存在方式与死亡的不可能性，第三节收束到外部与中性。章末的问题是：外部被达到了，它的名称却还没有着落。"),
    ("p", "第三章追问神圣。观看的禁令、否定神学的失败、哈特的“无神圣的神圣”，以及布朗肖与马里翁在语言上的分歧，共同回答外部从哪里来。章末的问题是：一个无人称的神圣是否还承认他人。"),
    ("p", "第四章与列维纳斯对照。il y a 是二人共同的起点；中性与他人的分歧，把文学与伦理、两种超越分开。结论回到标题：现象与还原的极限意味着什么，布朗肖究竟站在哪一边。"),
]

NOTES = {
    300: "Simon Critchley, *Very Little… Almost Nothing: Death, Philosophy, Literature*, 2nd ed., London: Routledge, 2004, pp. 77–85, 109.",
    301: "William Large, «Maurice Blanchot and the Question of Literature», *Journal of the British Society for Phenomenology*, 1999, 30(1): 88–96；吴博：《文学书写的现象学还原——莫里斯·布朗肖的文学现象学研究》，《外国语文研究（辑刊）》，2024年第3期，第252–262页；Alex Obrigewitsch, «The Image of Impossibility: Binding Literature and Phenomenology — Blanchot and Levinas», *Studia Phaenomenologica*, 2023, 23: 201–220.",
    302: "Kevin Hart, *The Dark Gaze: Maurice Blanchot and the Sacred*, Chicago: University of Chicago Press, 2004, pp. 11, 16.",
    303: "Hart, *The Dark Gaze*, p. 11： “Like others before him, Blanchot wishes to retain the sacred and to leave religion… his position might be suggested by coining the expression ‘the sacred without the sacred.’”",
    304: "乔治·巴塔耶语，转引自 Hart, *The Dark Gaze*, p. 23。",
    305: "鲁道夫·奥托：《论神圣》，成穷、周邦宪译，成都：四川人民出版社，1995年，第二至四章；英文本见 Rudolf Otto, *The Idea of the Holy*, trans. John W. Harvey, London: Oxford University Press, 1923, chs. 2–4。",
    306: "费尔巴哈与巴特的相关论述，参见卡斯培：《现代语境的上帝观念》，罗选名译，上海：华东师范大学出版社，2008年，第131页。",
    307: "汉斯·约纳斯：《海德格尔与神学》，载刘小枫编：《海德格尔与有限性思想》，孙周兴等译，北京：华夏出版社，2007年，第【待核】页。",
    308: "Otto, *The Idea of the Holy*, chs. 2–4.",
    309: "Hart, *The Dark Gaze*, pp. 11, 16.",
}


def run(text, italic=False, hint=True):
    r = etree.SubElement(etree.Element(q("r")), q("r"))
    rp = etree.SubElement(r, q("rPr"))
    if italic:
        etree.SubElement(rp, q("i"))
        etree.SubElement(rp, q("iCs"))
    elif hint:
        f = etree.SubElement(rp, q("rFonts"))
        f.set(q("hint"), "eastAsia")
    t = etree.SubElement(r, q("t"))
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = text
    return r


def fnref(fid):
    r = etree.Element(q("r"))
    rp = etree.SubElement(r, q("rPr"))
    st = etree.SubElement(rp, q("rStyle"))
    st.set(q("val"), "167")
    ref = etree.SubElement(r, q("footnoteReference"))
    ref.set(q("id"), str(fid))
    return r


def build_body(template_p, text):
    p = copy.deepcopy(template_p)
    pr = p.find(q("pPr"))
    for child in list(p):
        if child is not pr:
            p.remove(child)
    pos = 0
    for m in re.finditer(r"\[\[(\d+)\]\]", text):
        if m.start() > pos:
            p.append(run(text[pos:m.start()]))
        p.append(fnref(int(m.group(1))))
        pos = m.end()
    if pos < len(text):
        p.append(run(text[pos:]))
    return p


def build_heading(template_p, text):
    p = copy.deepcopy(template_p)
    pr = p.find(q("pPr"))
    for child in list(p):
        if child is not pr:
            p.remove(child)
    p.append(run(text))
    return p


def note_paras(text):
    out = []
    pos = 0
    segs = []
    for m in re.finditer(r"\*([^*]+)\*", text):
        if m.start() > pos:
            segs.append((text[pos:m.start()], False))
        segs.append((m.group(1), True))
        pos = m.end()
    if pos < len(text):
        segs.append((text[pos:], False))
    return segs


def build_footnote(fid, text, tpl_p):
    fn = etree.Element(q("footnote"))
    fn.set(q("id"), str(fid))
    p = copy.deepcopy(tpl_p)
    fn.append(p)
    # keep pPr + the footnoteRef run only
    kids = list(p)
    keep = []
    for k in kids:
        if k.tag == q("pPr"):
            keep.append(k)
            continue
        if k.tag == q("r") and k.find(q("rPr")) is not None and k.find(q("rPr")).find(q("rStyle")) is not None:
            keep.append(k)
            break
        keep.append(k)
    for k in list(p):
        p.remove(k)
    for k in keep:
        p.append(k)
    p.append(run(" ", hint=False))
    for seg, ital in note_paras(text):
        p.append(run(seg, italic=ital, hint=not ital))
    return fn


def main():
    d = Document(SRC)
    paras = d.paragraphs
    start = end = None
    for i, p in enumerate(paras):
        t = p.text.strip()
        if t == "四、两个缺口":
            start = i
        if start is not None and p.style.name == "Heading 1" and t.startswith("第一章"):
            end = i
            break
    if start is None or end is None:
        sys.exit("block not found: %s %s" % (start, end))

    old = [p._p for p in paras[start:end]]
    tpl_body = paras[start + 1]._p
    tpl_head = paras[start]._p
    anchor = old[0]

    for kind, text in TEXT:
        if kind == "h2":
            el = build_heading(tpl_head, text)
        else:
            el = build_body(tpl_body, text)
        anchor.addprevious(el)

    for el in old:
        el.getparent().remove(el)

    # footnotes
    fpart = None
    for part in d.part.package.iter_parts():
        if str(part.partname).endswith("footnotes.xml"):
            fpart = part
    root = etree.fromstring(fpart.blob)
    tpl_fn_p = None
    for fn in root.findall(q("footnote")):
        if fn.get(q("id")) == "13":
            tpl_fn_p = fn.find(q("p"))
    for fid in sorted(NOTES):
        root.append(build_footnote(fid, NOTES[fid], tpl_fn_p))
    # drop orphaned notes 13-22
    for fn in list(root.findall(q("footnote"))):
        if fn.get(q("id")) in {str(i) for i in range(13, 23)}:
            root.remove(fn)
    fpart._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

    d.save(SRC)
    print("paras replaced:", len(old), "-> inserted", len(TEXT))
    print("footnotes added:", len(NOTES))


if __name__ == "__main__":
    main()
