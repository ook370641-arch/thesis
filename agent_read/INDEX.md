# agent_read 索引

可读层：原始文件的 Markdown 转写与批注汇编，由 `tools/build_agent_read.py` 生成。原始文件仍在原目录，**只读**。

- `own/`：作者本人写的稿件、笔记、PPT（docx 与同名 txt 只保留 docx 版本）
- `annotations/`：作者在 PDF 上的高亮与手写批注（按 PDF 物理页码）
- `sources/`：PDF 全文（按页分隔，用于检索引文与核对页码）

## 一、自有文字（第一优先级）

| 分组 | 文件 | 字数 | 原文件 | 备注 |
|---|---|---:|---|---|
| 一手稿件 | [summary（来自AI）](<own/一手稿件/summary（来自AI）.md>) | 7847 | `一手稿件/summary（来自AI）.txt` |  |
| 一手稿件 | [宗教现象学 - 终稿](<own/一手稿件/宗教现象学 - 终稿.md>) | 34128 | `一手稿件/宗教现象学 - 终稿.txt` |  |
| 一手稿件 | [布朗肖术语表](<own/一手稿件/布朗肖术语表.md>) | 2630 | `一手稿件/布朗肖术语表.docx` |  |
| 一手稿件 | [布朗肖讲稿](<own/一手稿件/布朗肖讲稿.md>) | 12607 | `一手稿件/布朗肖讲稿.docx` |  |
| 一手稿件 | [开题报告](<own/一手稿件/开题报告.md>) | 4869 | `一手稿件/开题报告.pptx` |  |
| 一手稿件 | [开题草稿](<own/一手稿件/开题草稿.md>) | 24606 | `一手稿件/开题草稿.docx` |  |
| 一手稿件 | [我的新思路](<own/一手稿件/我的新思路.md>) | 1409 | `一手稿件/我的新思路.docx` |  |
| 一手稿件 | [我的毕业论文开题](<own/一手稿件/我的毕业论文开题.md>) | 29059 | `一手稿件/我的毕业论文开题.docx` |  |
| 一手稿件 | [我的综述](<own/一手稿件/我的综述.md>) | 5548 | `一手稿件/我的综述.txt` |  |
| 一手稿件 | [报告：从此在到他者](<own/一手稿件/报告：从此在到他者.md>) | 4137 | `一手稿件/报告：从此在到他者.txt` |  |
| 一手稿件 | [现象的极限与还原的不可能性](<own/一手稿件/现象的极限与还原的不可能性.md>) | 4853 | `一手稿件/现象的极限与还原的不可能性.pptx` |  |
| 一手稿件 | [禁令 作为内在的超越 论布朗肖写作中的神圣](<own/一手稿件/禁令 作为内在的超越 论布朗肖写作中的神圣.md>) | 11254 | `一手稿件/禁令 作为内在的超越 论布朗肖写作中的神圣.txt` |  |
| 一手稿件 | [禁令，作为内在的超越](<own/一手稿件/禁令，作为内在的超越.md>) | 17420 | `一手稿件/禁令，作为内在的超越.docx` |  |
| 一手稿件 | [老师的反馈](<own/一手稿件/老师的反馈.md>) | 268 | `一手稿件/老师的反馈.docx` |  |
| 一手稿件 | [（第一部分）布朗肖 现象学](<own/一手稿件/（第一部分）布朗肖 现象学.md>) | 11353 | `一手稿件/（第一部分）布朗肖 现象学.docx` |  |
| 一手稿件 | [（第三部分）布朗肖与神学（Critchley，hart）](<own/一手稿件/（第三部分）布朗肖与神学（Critchley，hart）.md>) | 6058 | `一手稿件/（第三部分）布朗肖与神学（Critchley，hart）.docx` |  |
| 一手稿件 | [（第二部分） 布朗肖 海德格尔 列维纳斯](<own/一手稿件/（第二部分） 布朗肖 海德格尔 列维纳斯.md>) | 7677 | `一手稿件/（第二部分） 布朗肖 海德格尔 列维纳斯.docx` |  |
| 根目录 | [余浩洋 硕士论文进展报告](<own/根目录/余浩洋 硕士论文进展报告.md>) | 12557 | `余浩洋 硕士论文进展报告.docx` |  |
| 文学与死亡的权利笔记 | [布朗肖](<own/文学与死亡的权利笔记/布朗肖.md>) | 42008 | `布朗肖/文学，与死亡的权利/布朗肖.docx` |  |
| 文学与死亡的权利笔记 | [布朗肖讲稿](<own/文学与死亡的权利笔记/布朗肖讲稿.md>) | 12607 | `布朗肖/文学，与死亡的权利/布朗肖讲稿.docx` |  |
| 文学与死亡的权利笔记 | [文学](<own/文学与死亡的权利笔记/文学.md>) | 14553 | `布朗肖/文学，与死亡的权利/文学.pptx` |  |
| 文学与死亡的权利笔记 | [文学，与死亡的权利](<own/文学与死亡的权利笔记/文学，与死亡的权利.md>) | 37207 | `布朗肖/文学，与死亡的权利/文学，与死亡的权利.docx` |  |
| 课程笔记 | [从面对面到肩并肩：艺术的理解](<own/课程笔记/从面对面到肩并肩：艺术的理解.md>) | 12638 | `法国文艺课程（萨特-梅洛庞蒂-布朗肖）/从面对面到肩并肩：艺术的理解.docx` |  |
| 课程笔记 | [文学](<own/课程笔记/文学.md>) | 14553 | `法国文艺课程（萨特-梅洛庞蒂-布朗肖）/文学.pptx` |  |
| 课程笔记 | [法国文艺课程笔记](<own/课程笔记/法国文艺课程笔记.md>) | 18834 | `法国文艺课程（萨特-梅洛庞蒂-布朗肖）/法国文艺课程笔记.docx` |  |
| 课程笔记 | [知觉现象学](<own/课程笔记/知觉现象学.md>) | 13020 | `法国文艺课程（萨特-梅洛庞蒂-布朗肖）/知觉现象学.docx` |  |
| 课程笔记 | [萨特](<own/课程笔记/萨特.md>) | 2841 | `法国文艺课程（萨特-梅洛庞蒂-布朗肖）/萨特.docx` |  |
| 虚无主义（低优先级） | [religious](<own/虚无主义（低优先级）/religious.md>) | 17736 | `虚无主义海德格尔-神学（相关性可疑）/religious.docx` |  |
| 虚无主义（低优先级） | [信件](<own/虚无主义（低优先级）/信件.md>) | 1492 | `虚无主义海德格尔-神学（相关性可疑）/信件.docx` |  |
| 虚无主义（低优先级） | [宗教现象学 - 终稿](<own/虚无主义（低优先级）/宗教现象学 - 终稿.md>) | 33305 | `虚无主义海德格尔-神学（相关性可疑）/宗教现象学 - 终稿.docx` |  |
| 虚无主义（低优先级） | [思想录](<own/虚无主义（低优先级）/思想录.md>) | 7330 | `虚无主义海德格尔-神学（相关性可疑）/思想录.docx` |  |
| 虚无主义（低优先级） | [虚无主义的思路](<own/虚无主义（低优先级）/虚无主义的思路.md>) | 10262 | `虚无主义海德格尔-神学（相关性可疑）/虚无主义的思路.docx` |  |
| 虚无主义（低优先级） | [虚无主义的神正论困境](<own/虚无主义（低优先级）/虚无主义的神正论困境.md>) | 13525 | `虚无主义海德格尔-神学（相关性可疑）/虚无主义的神正论困境.docx` |  |
| 虚无主义（低优先级） | [虚无主义讲座](<own/虚无主义（低优先级）/虚无主义讲座.md>) | 7498 | `虚无主义海德格尔-神学（相关性可疑）/虚无主义讲座.docx` |  |
| 虚无主义（低优先级） | [遭遇具体](<own/虚无主义（低优先级）/遭遇具体.md>) | 3731 | `虚无主义海德格尔-神学（相关性可疑）/遭遇具体.docx` |  |

## 二、PDF（批注为第二优先级）

| 目录 | 全文 | 页数 | 批注 | 手写批注 | 批注汇编 | 备注 |
|---|---|---:|---:|---:|---|---|
| . | [nju论文模板](<sources/nju论文模板.md>) | 129 | 0 | 0 | — |  |
| 其他书籍 | [Phenomenology and the Theological Turn. The French Debate (Dominique J](<sources/Phenomenology and the Theological Turn. The French Debate (Dominique J.md>) | 254 | 0 | 0 | — |  |
| 其他书籍 | [Very Little _ _ _ Almost Nothing_ Death, Philosophy and](<sources/Very Little _ _ _ Almost Nothing_ Death, Philosophy and.md>) | 305 | 468 | 302 | [Very Little _ _ _ Almost Nothing_ Death, Philosophy and](<annotations/Very Little _ _ _ Almost Nothing_ Death, Philosophy and.md>) |  |
| 其他书籍 | [论“神圣” (Rudolf Otto)（OCR）](<sources/论“神圣” (Rudolf Otto)（OCR）.md>) | 327 | 470 | 0 | [论“神圣” (Rudolf Otto)（OCR）](<annotations/论“神圣” (Rudolf Otto)（OCR）.md>) |  |
| 其他书籍 | [论现象学的神学与科学转向_丁耘](<sources/论现象学的神学与科学转向_丁耘.md>) | 16 | 10 | 0 | [论现象学的神学与科学转向_丁耘](<annotations/论现象学的神学与科学转向_丁耘.md>) |  |
| 列维纳斯 | [Radical passivity _ Lévinas, Blanchot, and Agamben](<sources/Radical passivity _ Lévinas, Blanchot, and Agamben.md>) | 212 | 27 | 14 | [Radical passivity _ Lévinas, Blanchot, and Agamben](<annotations/Radical passivity _ Lévinas, Blanchot, and Agamben.md>) |  |
| 列维纳斯 | [SELF AND OTHER](<sources/SELF AND OTHER.md>) | 206 | 1 | 0 | [SELF AND OTHER](<annotations/SELF AND OTHER.md>) |  |
| 列维纳斯 | [The Cambridge Companion to Levinas (Cambridge Companions to](<sources/The Cambridge Companion to Levinas (Cambridge Companions to.md>) | 322 | 0 | 0 | — |  |
| 列维纳斯 | [“异于存在”_列维纳斯论神...——对海德格尔的接续与歧出_王光耀](<sources/“异于存在”_列维纳斯论神...——对海德格尔的接续与歧出_王光耀.md>) | 10 | 0 | 0 | — |  |
| 布朗肖 | [After Blanchot_ Literature, Criticism, Philosophy (Monash](<sources/After Blanchot_ Literature, Criticism, Philosophy (Monash.md>) | 292 | 0 | 0 | — |  |
| 布朗肖 | [Blanchot The Demand of Writing](<sources/Blanchot The Demand of Writing.md>) | 249 | 0 | 0 | — |  |
| 布朗肖 | [Blanchot's vigilance _ literature, phenomenology, and the](<sources/Blanchot's vigilance _ literature, phenomenology, and the.md>) | 177 | 3 | 1 | [Blanchot's vigilance _ literature, phenomenology, and the](<annotations/Blanchot's vigilance _ literature, phenomenology, and the.md>) |  |
| 布朗肖 | [Blanchot_ Extreme Contemporary](<sources/Blanchot_ Extreme Contemporary.md>) | 315 | 96 | 64 | [Blanchot_ Extreme Contemporary](<annotations/Blanchot_ Extreme Contemporary.md>) |  |
| 布朗肖 | [Derrida, Heidegger, Blanchot sources of Derrida's notion](<sources/Derrida, Heidegger, Blanchot sources of Derrida's notion.md>) | 235 | 0 | 0 | — |  |
| 布朗肖 | [The Dark Gaze Blanchot and the Sacred](<sources/The Dark Gaze Blanchot and the Sacred.md>) | 320 | 151 | 66 | [The Dark Gaze Blanchot and the Sacred](<annotations/The Dark Gaze Blanchot and the Sacred.md>) |  |
| 布朗肖 | [The Space of Literature](<sources/The Space of Literature.md>) | 296 | 0 | 0 | — |  |
| 布朗肖 | [[布朗肖作品集]从卡夫卡到卡夫卡 ([法] 莫里斯·布朗肖 著 潘怡帆 译)（OCR）](<sources/[布朗肖作品集]从卡夫卡到卡夫卡 ([法] 莫里斯·布朗肖 著 潘怡帆 译)（OCR）.md>) | 323 | 0 | 0 | — |  |
| 布朗肖 | [milon-2015-blanchot-et-merleau-ponty-autour-de-limpossible-nomination](<sources/milon-2015-blanchot-et-merleau-ponty-autour-de-limpossible-nomination.md>) | 13 | 0 | 0 | — |  |
| 布朗肖 | [导读布朗肖 ((英)乌尔里希·哈泽 (英)威廉·拉奇)](<sources/导读布朗肖 ((英)乌尔里希·哈泽 (英)威廉·拉奇).md>) | 222 | 281 | 56 | [导读布朗肖 ((英)乌尔里希·哈泽 (英)威廉·拉奇)](<annotations/导读布朗肖 ((英)乌尔里希·哈泽 (英)威廉·拉奇).md>) |  |
| 布朗肖 | [The Work of Fire (Maurice Blanchot)（OCR）](<sources/The Work of Fire (Maurice Blanchot)（OCR）.md>) | 24 | 0 | 0 | — |  |
| 布朗肖 | [文学空间 ([法] 莫里斯·布朗肖 著 顾嘉琛 译)](<sources/文学空间 ([法] 莫里斯·布朗肖 著 顾嘉琛 译).md>) | 297 | 0 | 0 | — | 无文本层（扫描件） |
| 布朗肖/文学，与死亡的权利 | [The Work of Fire (Maurice Blanchot)（OCR）-2](<sources/The Work of Fire (Maurice Blanchot)（OCR）-2.md>) | 24 | 0 | 0 | — |  |
| 布朗肖/文学，与死亡的权利 | [The Work of Fire (Maurice Blanchot)](<sources/The Work of Fire (Maurice Blanchot).md>) | 24 | 0 | 0 | — | 无文本层（扫描件） |
| 布朗肖/文学，与死亡的权利 | [[布朗肖作品集]从卡夫卡到卡夫卡 ([法] 莫里斯·布朗肖 著 潘怡帆 译)（OCR）-2](<sources/[布朗肖作品集]从卡夫卡到卡夫卡 ([法] 莫里斯·布朗肖 著 潘怡帆 译)（OCR）-2.md>) | 56 | 0 | 0 | — |  |
| 文献补全 | [Alloa-Bare-Exteriority](<sources/Alloa-Bare-Exteriority.md>) | 14 | 0 | 0 | — |  |
| 法国文艺课程（萨特-梅洛庞蒂-布朗肖）/04-梅洛庞蒂与法国现象学 | [Philosophy Compass - 2009 - Carman - Merleau‐Ponty and the Mystery of ](<sources/Philosophy Compass - 2009 - Carman - Merleau‐Ponty and the Mystery of .md>) | 9 | 0 | 0 | — |  |
| 法国文艺课程（萨特-梅洛庞蒂-布朗肖）/04-梅洛庞蒂与法国现象学/中文研究文献 | [Hoelzl-A_Scandal_for_Thought_Le_neutre](<sources/Hoelzl-A_Scandal_for_Thought_Le_neutre.md>) | 16 | 0 | 0 | — |  |
| 法国文艺课程（萨特-梅洛庞蒂-布朗肖）/04-梅洛庞蒂与法国现象学/中文研究文献 | [Iyer-WRITE_WRITE_Testimony_Judaism_Infinite](<sources/Iyer-WRITE_WRITE_Testimony_Judaism_Infinite.md>) | 26 | 0 | 0 | — |  |
| 法国文艺课程（萨特-梅洛庞蒂-布朗肖）/04-梅洛庞蒂与法国现象学/中文研究文献 | [Sealey-The_face_of_the_il_y_a-Levinas_Blanchot_impersonal_existence](<sources/Sealey-The_face_of_the_il_y_a-Levinas_Blanchot_impersonal_existence.md>) | 18 | 0 | 0 | — |  |
| 法国文艺课程（萨特-梅洛庞蒂-布朗肖）/04-梅洛庞蒂与法国现象学/中文研究文献 | [Writing_and_Exteriority_in_Maurice_Blanchot](<sources/Writing_and_Exteriority_in_Maurice_Blanchot.md>) | 234 | 0 | 0 | — |  |
| 法国文艺课程（萨特-梅洛庞蒂-布朗肖）/04-梅洛庞蒂与法国现象学/中文研究文献 | [Zahavi-Applied_phenomenology_why_it_is_safe_to_ignore_the_epoche](<sources/Zahavi-Applied_phenomenology_why_it_is_safe_to_ignore_the_epoche.md>) | 15 | 0 | 0 | — |  |
| 法国文艺课程（萨特-梅洛庞蒂-布朗肖）/04-梅洛庞蒂与法国现象学/中文研究文献 | [王嘉军-从中性到他人_列维纳斯论布朗肖](<sources/王嘉军-从中性到他人_列维纳斯论布朗肖.md>) | 13 | 0 | 0 | — |  |
| 法国文艺课程（萨特-梅洛庞蒂-布朗肖） | [Phenomenology of Perception (Maurice Merleau-Ponty, Taylor Carman etc.](<sources/Phenomenology of Perception (Maurice Merleau-Ponty, Taylor Carman etc..md>) | 697 | 104 | 13 | [Phenomenology of Perception (Maurice Merleau-Ponty, Taylor Carman etc.](<annotations/Phenomenology of Perception (Maurice Merleau-Ponty, Taylor Carman etc..md>) |  |
| 法国文艺课程（萨特-梅洛庞蒂-布朗肖） | [感性的抵抗 梅洛-庞蒂对透明性的批判 (艾曼努埃尔·埃洛阿)（OCR）](<sources/感性的抵抗 梅洛-庞蒂对透明性的批判 (艾曼努埃尔·埃洛阿)（OCR）.md>) | 290 | 85 | 0 | [感性的抵抗 梅洛-庞蒂对透明性的批判 (艾曼努埃尔·埃洛阿)（OCR）](<annotations/感性的抵抗 梅洛-庞蒂对透明性的批判 (艾曼努埃尔·埃洛阿)（OCR）.md>) |  |
