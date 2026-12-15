"""Style-layer fixes for 论文初稿.docx (content untouched).

1. Drop eastAsiaTheme from every rFonts so the theme's Japanese font
   (ＭＳ ゴシック) stops overriding the explicit 黑体/宋体.
2. Mark the document's East Asian language as zh-CN.
3. Convert 「」 to “” in body and footnote text.
"""
import re
import shutil
import zipfile

SRC = "deliverables/论文初稿.docx"
TMP = "output/.tmp_fix.docx"


def fix_rfonts(xml):
    def repl(m):
        tag = m.group(0)
        tag = re.sub(r'\s+w:eastAsiaTheme="[^"]*"', "", tag)
        return tag
    xml = re.sub(r"<w:rFonts[^>]*/>", repl, xml)
    # any rStyle/theme leftovers in rPr are harmless once the attribute is gone
    return xml


def main():
    shutil.copyfile(SRC, TMP)
    zin = zipfile.ZipFile(TMP)
    items = [(i, zin.read(i.filename)) for i in zin.infolist()]
    zin.close()

    out = []
    for info, data in items:
        name = info.filename
        if name in ("word/styles.xml", "word/document.xml", "word/footnotes.xml"):
            xml = data.decode("utf-8")
            xml = fix_rfonts(xml)
            xml = xml.replace("「", "“").replace("」", "”")
            if name == "word/styles.xml":
                xml = xml.replace('w:eastAsia="en-US"', 'w:eastAsia="zh-CN"')
                xml = xml.replace('w:val="en-US"', 'w:val="en-US"')
            data = xml.encode("utf-8")
        out.append((info, data))

    with zipfile.ZipFile(SRC, "w", zipfile.ZIP_DEFLATED) as z:
        for info, data in out:
            z.writestr(info, data)
    print("styles fixed")


if __name__ == "__main__":
    main()
