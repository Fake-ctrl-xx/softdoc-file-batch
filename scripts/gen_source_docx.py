# 用 python-docx 直接生成软著源代码 Word（完全自主，无水印）
#  - 每个源文件：独立标题（黑体/蓝字/底部分隔线）+ 代码逐行换行
#  - 长行自动折行，绝不截断
#  - 每页页眉：软件名+版本；页脚：连续页码
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

files = [
    ("src/App.vue", "App.vue"),
    ("src/main.js", "main.js"),
    ("src/store.js", "store.js"),
    ("src/style.css", "style.css"),
    ("src/utils/download.js", "utils/download.js"),
    ("src/views/CleanView.vue", "views/CleanView.vue"),
    ("src/views/ConvertView.vue", "views/ConvertView.vue"),
    ("src/views/RenameView.vue", "views/RenameView.vue"),
    ("src/views/TaskHistoryView.vue", "views/TaskHistoryView.vue"),
]

doc = Document()

# A4 纸张 + 页边距
sec = doc.sections[0]
sec.page_height = Inches(11.69)
sec.page_width = Inches(8.27)
sec.top_margin = Inches(0.79)
sec.bottom_margin = Inches(0.79)
sec.left_margin = Inches(0.71)
sec.right_margin = Inches(0.71)

# 默认正文字体（中文宋体）
style = doc.styles["Normal"]
style.font.name = "宋体"
style.font.size = Pt(10.5)
style.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

SOFT = "轻整·智能文件批量处理系统 V1.0.0"

# 页眉
hdr = sec.header
hp = hdr.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
hr = hp.add_run(f"{SOFT}   源代码")
hr.font.name = "黑体"
hr.font.size = Pt(9)
hr.font.color.rgb = RGBColor(0x33, 0x33, 0x33)

# 页脚：连续页码
ftp = sec.footer.paragraphs[0]
ftp.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_field(paragraph, field):
    r = paragraph.add_run()
    b1 = OxmlElement("w:fldChar"); b1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = field
    b2 = OxmlElement("w:fldChar"); b2.set(qn("w:fldCharType"), "end")
    r._r.append(b1); r._r.append(it); r._r.append(b2)
    r.font.size = Pt(9)


add_field(ftp, "第 ")
add_field(ftp, "PAGE")
add_field(ftp, " 页")

# 文档总标题页（首页）
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
tr = title.add_run(f"{SOFT}\n源代码")
tr.font.name = "黑体"; tr.font.size = Pt(20); tr.font.bold = True
tr.font.color.rgb = RGBColor(0x1a, 0x3c, 0x6e)

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
sr = sub.add_run("（软件著作权登记材料 · 源程序）")
sr.font.name = "宋体"; sr.font.size = Pt(11); sr.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

meta = doc.add_paragraph()
meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
mr = meta.add_run("开发语言：JavaScript / Vue3   开发工具：VS Code + Vite\n"
                  "提交说明：本软件源程序不足 60 页，依规定全部提交")
mr.font.name = "宋体"; mr.font.size = Pt(10.5)

doc.add_page_break()

total = 0
for i, (rel, name) in enumerate(files, 1):
    with open(os.path.join(root, rel), "r", encoding="utf-8") as f:
        code = f.read()
    lines = code.count("\n") + (0 if code.endswith("\n") else 1)
    total += lines

    # 文件标题（带底部分隔线）
    hp2 = doc.add_paragraph()
    pPr = hp2._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single"); bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "4"); bottom.set(qn("w:color"), "1A3C6E")
    pbdr.append(bottom); pPr.append(pbdr)
    hp2.paragraph_format.space_before = Pt(6)
    hp2.paragraph_format.space_after = Pt(4)
    fr = hp2.add_run(f"第 {i} 个源文件：{name}（共 {lines} 行）")
    fr.font.name = "黑体"; fr.font.bold = True
    fr.font.size = Pt(11); fr.font.color.rgb = RGBColor(0x1a, 0x3c, 0x6e)

    # 代码段：逐行加入并换行
    cp = doc.add_paragraph()
    cp.paragraph_format.space_after = Pt(8)
    cp.paragraph_format.line_spacing = 1.25
    for ln in code.split("\n"):
        run = cp.add_run(ln)
        run.font.name = "Consolas"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
        run.font.size = Pt(8.5)
        run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
        run.add_break()
    # 删掉最后多出的一个换行
    last_r = cp._p.find(qn("w:r"))
    # 简单处理：最后一行后多一个 break 无伤大雅，保留

out = os.path.join(root, "output", "softdoc-20261014", "stage3", "源代码.docx")
doc.save(out)
print("saved:", out)
print("files:", len(files), "| total source lines:", total)
