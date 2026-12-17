# 生成软著源代码 Word 用的规范 HTML：
#  - 每个源文件独立"文件名标题"，与代码明显区分
#  - 代码 white-space: pre-wrap + word-break，长行自动换行，绝不截断
#  - 保留每页页眉（软件名+版本）与页脚连续页码
import html
import os

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 软著提交顺序（与产品功能结构一致）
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

sections = []
total = 0
for rel, name in files:
    p = os.path.join(root, rel)
    with open(p, "r", encoding="utf-8") as f:
        code = f.read()
    lines = code.count("\n") + (0 if code.endswith("\n") else 1)
    total += lines
    escaped = html.escape(code)
    # 文件名标题独立成段，代码单独 pre 且可换行
    sections.append(
        f'<div class="file">'
        f'<h2 class="fname">第 {len(sections)+1} 个源文件：{name}'
        f'（共 {lines} 行）</h2>'
        f'<pre class="code">{escaped}</pre>'
        f'</div>'
    )

body = "\n".join(sections)

doc = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<style>
  @page {{
    size: A4;
    margin: 2cm 1.8cm;
    @top-center {{ content: "轻整·智能文件批量处理系统 V1.0.0  源代码"; }}
    @bottom-center {{ content: "第 " counter(page) " 页 / 共 " counter(pages) " 页"; }}
  }}
  body {{ font-family: "宋体", SimSun, serif; color: #000000; }}
  .file {{ page-break-before: always; }}
  .file:first-child {{ page-break-before: auto; }}
  h2.fname {{
    font-family: "黑体", SimHei, sans-serif;
    font-size: 12pt; font-weight: bold; color: #1a3c6e;
    border-left: 4px solid #1a3c6e; padding-left: 8px; margin: 6px 0 10px 0;
  }}
  pre.code {{
    font-family: Consolas, "Courier New", "宋体", monospace;
    font-size: 8.5pt; line-height: 1.35; color: #000000;
    white-space: pre-wrap; word-break: break-all; word-wrap: break-word;
    margin: 0; text-indent: 0;
  }}
</style>
</head>
<body>
{body}
</body>
</html>'''

out = os.path.join(root, "output", "softdoc-20261014", "stage2", "code.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(doc)
print("written:", out)
print("files:", len(files), "| total source lines:", total)
