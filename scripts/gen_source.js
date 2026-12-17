// 合并 src/ 下所有源码为单一文本，用于软著源代码提交
// 用法：node scripts/gen_source.js
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const root = path.resolve(__dirname, '..', 'src')
const outFile = path.resolve(__dirname, '..', 'source_all.txt')

const exts = new Set(['.js', '.vue', '.css'])

function walk(dir) {
  const res = []
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name)
    if (entry.isDirectory()) res.push(...walk(full))
    else if (exts.has(path.extname(entry.name))) res.push(full)
  }
  return res.sort()
}

const files = walk(root)
const parts = []
let totalLines = 0
for (const f of files) {
  const rel = path.relative(root, f)
  const code = fs.readFileSync(f, 'utf-8')
  const lines = code.split('\n').length
  totalLines += lines
  parts.push(`\n/* ============ 文件: ${rel} (${lines} 行) ============ */\n`)
  parts.push(code)
}

const header = `/*\n * 轻整·智能文件批量处理系统 V1.0.0\n * 源代码合并文件（用于软件著作权登记）\n * 合计 ${files.length} 个源文件，${totalLines} 行\n */\n`
fs.writeFileSync(outFile, header + parts.join('\n'), 'utf-8')
console.log(`已生成 ${outFile}`)
console.log(`源文件数: ${files.length}，总行数: ${totalLines}`)
console.log('不足 60 页（3000 行）需全部提交，无需截取前后页。')
