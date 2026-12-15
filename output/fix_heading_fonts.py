"""Give heading styles an explicit 黑体 East Asian font (WPS-saved docx)."""
import re
import zipfile

SRC = "deliverables/论文初稿.docx"
HEAD_KEEP = ("heading", "title", "subtitle", "toc heading")


def is_heading(name):
    n = name.lower()
    return any(n.startswith(h) or n.startswith(h.replace(" heading", "")) for h in HEAD_KEEP) or n.startswith("heading")


def main():
    zin = zipfile.ZipFile(SRC)
    items = [(i, zin.read(i.filename)) for i in zin.infolist()]
    zin.close()

    out = []
    patched = []
    for info, data in items:
        if info.filename == "word/styles.xml":
            xml = data.decode("utf-8")

            def block(m):
                b = m.group(0)
                nm = re.search(r'<w:name w:val="([^"]*)"', b)
                if not nm or not is_heading(nm.group(1)):
                    return b
                if 'w:eastAsia="' in b:
                    return b

                def rf(mm):
                    tag = mm.group(0)
                    if tag.endswith("/>"):
                        return tag[:-2] + ' w:eastAsia="黑体"/>'
                    return tag[:-1] + ' w:eastAsia="黑体">'

                if "<w:rFonts" in b:
                    patched.append(nm.group(1))
                    return re.sub(r"<w:rFonts[^>]*>", rf, b, count=1)
                return b

            xml = re.sub(r"<w:style [\s\S]*?</w:style>", block, xml)
            data = xml.encode("utf-8")
        out.append((info, data))

    with zipfile.ZipFile(SRC, "w", zipfile.ZIP_DEFLATED) as z:
        for info, data in out:
            z.writestr(info, data)
    print("patched:", sorted(set(patched)))


if __name__ == "__main__":
    main()
