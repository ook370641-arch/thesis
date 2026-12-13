import tempfile
import unittest
import zipfile
from pathlib import Path

from read_documents import read_docx, read_document, read_pdf


W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
W15 = "http://schemas.microsoft.com/office/word/2012/wordml"


class DocumentReaderTests(unittest.TestCase):
    def test_docx_text_comment_anchor_and_resolved_state(self):
        document = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
        <w:document xmlns:w="{W}"><w:body>
          <w:p><w:commentRangeStart w:id="0"/><w:r><w:t>赫尔</w:t></w:r>
            <w:r><w:t>密斯</w:t></w:r><w:commentRangeEnd w:id="0"/>
            <w:r><w:commentReference w:id="0"/></w:r></w:p>
          <w:p><w:r><w:t>后续正文</w:t></w:r></w:p>
        </w:body></w:document>'''
        comments = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
        <w:comments xmlns:w="{W}" xmlns:w14="{W14}">
          <w:comment w:id="0" w:author="王老师" w:date="2026-12-14T10:00:00Z">
            <w:p w14:paraId="AAAA0001"><w:r><w:t>这里需要解释。</w:t></w:r></w:p>
          </w:comment>
        </w:comments>'''
        extended = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
        <w15:commentsEx xmlns:w15="{W15}">
          <w15:commentEx w15:paraId="AAAA0001" w15:done="1"/>
        </w15:commentsEx>'''
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "commented.docx"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", document)
                archive.writestr("word/comments.xml", comments)
                archive.writestr("word/commentsExtended.xml", extended)
            result = read_docx(path, include_text=True)
        self.assertEqual(result["comment_count"], 1)
        self.assertEqual(result["text"], "赫尔密斯\n\n后续正文")
        comment = result["comments"][0]
        self.assertEqual(comment["selected_text"], "赫尔密斯")
        self.assertEqual(comment["content"], "这里需要解释。")
        self.assertEqual(comment["author"], "王老师")
        self.assertTrue(comment["resolved"])
        self.assertTrue(comment["anchor_found"])

    def test_pdf_highlight_note_and_marked_text(self):
        import pymupdf

        document = pymupdf.open()
        page = document.new_page()
        page.insert_text((72, 72), "Hello world")
        rects = page.search_for("Hello")
        annot = page.add_highlight_annot(rects)
        annot.set_info(title="Reviewer", content="Remember this")
        annot.update()
        data = document.tobytes()
        document.close()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "annotated.pdf"
            path.write_bytes(data)
            result = read_pdf(path, include_text=True)
        self.assertEqual(result["annotation_count"], 1)
        annotation = result["annotations"][0]
        self.assertEqual(annotation["content"], "Remember this")
        self.assertEqual(annotation["selected_text"], "Hello")
        self.assertIn("Hello world", result["text"])

    def test_html_with_pdf_extension_is_reported_as_an_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fake.pdf"
            path.write_text("<!DOCTYPE html><title>Access denied</title>", encoding="utf-8")
            result = read_document(path)
        self.assertEqual(result["status"], "error")
        self.assertIn("Invalid PDF header", result["error"])


if __name__ == "__main__":
    unittest.main()
