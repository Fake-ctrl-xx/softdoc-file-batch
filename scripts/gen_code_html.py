# 把合并后的源代码文本包装成带软著页眉/页码的 HTML（formatter 产物）
import html
import os

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(root, 'source_all.txt')
out = os.path.join(root, 'output', 'softdoc-20261014', 'stage2', 'code.html')

with open(src, 'r', encoding='utf-8') as f:
    code = f.read()

escaped = html.escape(code)

tpl = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<style>
  @page {
    @top-center { content: "轻整·智能文件批量处理系统 V1.0.0"; }
    @bottom-center { content: "第 " counter(page) " 页"; }
  }
  body { font-family: Consolas, "Courier New", monospace; font-size: 9pt; color: #000000; }
  pre { white-space: pre; text-indent: 0; margin: 0; }
</style>
</head>
<body>
<pre>__CODE__</pre>
</body>
</html>'''

doc = tpl.replace('__CODE__', escaped)
with open(out, 'w', encoding='utf-8') as f:
    f.write(doc)
print('written:', out, '| source lines:', code.count(chr(10)) + 1)
