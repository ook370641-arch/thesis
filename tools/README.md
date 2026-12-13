# 当前项目的 Word 和 PDF 阅读方法

不需要 Microsoft Office，也不需要 `office-cli`。`.docx` 直接按 OOXML 读取，PDF 使用 PyMuPDF。工具只读原文件，不会修改论文或批注。

## 环境

机器已有 `uv`，以下命令会按需使用缓存中的 PyMuPDF，不需要单独安装 Python：

```powershell
uv run --with pymupdf python tools/read_documents.py . --out output/document-reviews
```

输出：

- `output/document-reviews/manifest.json`：全部结构化批注，含 PDF 页码、批注内容、高亮原文；Word 评论含作者、日期、对应原文、所在段落和解决状态。
- `output/document-reviews/annotations.md`：可顺序阅读的批注总览。

## 读取一个文件及其全文

```powershell
uv run --with pymupdf python tools/read_documents.py "一手稿件\老师的反馈.docx" --text --out output/one-document
uv run --with pymupdf python tools/read_documents.py "书籍\Very Little _ _ _ Almost Nothing_ Death, Philosophy and.pdf" --text --out output/one-book
```

全文写入输出目录的 `text/` 下。PDF 全文保留页码分隔。目录模式加 `--text` 会提取全部文件正文，体积较大；只读批注时不要加。

## 验证

```powershell
uv run --with pymupdf python -m unittest discover -s tools -p "test_*.py" -v
```

测试覆盖 Word 跨文本运行批注锚点、中文批注、解决状态和正文提取，以及 PDF 高亮原文和文字批注。

## 边界

- 当前项目只有 `.docx`，没有旧版二进制 `.doc`；本工具不宣称支持 `.doc`。
- PDF 高亮原文来自页面文本层。扫描件若没有 OCR 文本层，能读到批注坐标和文字批注，但无法可靠还原高亮覆盖的原文。
- 扩展名为 `.pdf` 但实际内容是 HTML/XML 的文件会明确报错，不会被误当作无批注的有效 PDF。
- 批注以文件中的真实注释对象为准；图片上直接画出的标记或普通正文中的“批注”字样不属于 PDF/Word 注释对象。

## 文件安全约定

- 工具代码、测试和说明只放在 `tools/`；提取结果、验证结果和临时产出只放在 `output/`。
- 源论文、书籍、笔记及其目录只读：不删除、不移动、不覆盖，也不执行接受修订或清除批注等写回操作。
- 不运行 `git clean`、`git reset --hard` 或任何递归删除命令来清理本项目。
- `.git/` 仅用于本地版本记录，不推送远程。

## 本地 Git 快照与误删恢复

查看是否有文件被修改或删除：

```powershell
git status --short
git diff --name-status
```

只恢复一个已提交过的文件（将示例路径替换为实际路径，不影响其他文件）：

```powershell
git restore --source=HEAD -- "一手稿件\老师的反馈.docx"
```

不要用 `git restore .` 批量恢复，因为它会同时覆盖尚未提交的修改。新文件只有在提交后才进入 Git 保护范围。
