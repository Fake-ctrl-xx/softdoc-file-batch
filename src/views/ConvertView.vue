<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import JSZip from 'jszip'
import { marked } from 'marked'
import { pushLog, addHistory } from '../store.js'
import { readFileAsText, readFileAsArrayBuffer, readFileAsDataURL, downloadText, downloadBlob } from '../utils/download.js'

const mode = ref('md2html')
const file = ref(null)
const imageTarget = ref('image/png')
const zipEntries = ref([])

function onFileChange(uploadFile) {
  file.value = uploadFile.raw
  zipEntries.value = []
}

async function convertMd() {
  if (!file.value) return ElMessage.warning('请上传 Markdown 文件')
  const md = await readFileAsText(file.value)
  const html = `<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><title>${file.value.name}</title>
<style>body{font-family:'Segoe UI','Microsoft YaHei',sans-serif;max-width:860px;margin:24px auto;line-height:1.8;color:#303133}
h1,h2,h3{border-bottom:1px solid #eee;padding-bottom:6px} code{background:#f5f7fa;padding:2px 6px;border-radius:4px}
pre{background:#1e1e1e;color:#d4d4d4;padding:12px;border-radius:6px;overflow:auto} blockquote{color:#909399;border-left:4px solid #409eff;margin:0;padding-left:12px}</style>
</head><body>${marked.parse(md)}</body></html>`
  const name = file.value.name.replace(/\.md$/i, '') + '.html'
  downloadText(html, name, 'text/html;charset=utf-8')
  addHistory({ type: 'MD→HTML', count: 1, note: name })
  pushLog('ok', `Markdown 转 HTML 完成：${name}`)
  ElMessage.success('已下载 HTML')
}

function loadImage(src) {
  return new Promise((resolve, reject) => {
    const img = new Image()
    img.onload = () => resolve(img)
    img.onerror = reject
    img.src = src
  })
}

async function convertImage() {
  if (!file.value) return ElMessage.warning('请上传图片文件')
  const dataUrl = await readFileAsDataURL(file.value)
  const img = await loadImage(dataUrl)
  const canvas = document.createElement('canvas')
  canvas.width = img.width
  canvas.height = img.height
  canvas.getContext('2d').drawImage(img, 0, 0)
  const mime = imageTarget.value
  const ext = mime === 'image/jpeg' ? 'jpg' : mime === 'image/webp' ? 'webp' : 'png'
  canvas.toBlob((blob) => {
    const name = file.value.name.replace(/\.[^.]+$/, '') + '.' + ext
    downloadBlob(blob, name)
    addHistory({ type: '图片格式互转', count: 1, note: `${file.value.name} → ${name}` })
    pushLog('ok', `图片转换完成：${name}`)
    ElMessage.success('已下载转换后的图片')
  }, mime, 0.92)
}

async function packZip() {
  if (!file.value && !multiFiles.value.length) return ElMessage.warning('请上传文件')
  const zip = new JSZip()
  const list = multiFiles.value.length ? multiFiles.value : [file.value]
  for (const f of list) {
    zip.file(f.name, await readFileAsArrayBuffer(f))
  }
  const blob = await zip.generateAsync({ type: 'blob' })
  downloadBlob(blob, `archive_${Date.now()}.zip`)
  addHistory({ type: '打包ZIP', count: list.length, note: '已生成 archive.zip' })
  pushLog('ok', `已打包 ${list.length} 个文件为 ZIP`)
  ElMessage.success('已下载 ZIP 包')
}

const multiFiles = ref([])
function onMultiChange(file, list) {
  multiFiles.value = list.map((f) => f.raw || f)
}

async function unpackZip() {
  if (!file.value) return ElMessage.warning('请上传 ZIP 文件')
  const buf = await readFileAsArrayBuffer(file.value)
  const zip = await JSZip.loadAsync(buf)
  const entries = []
  zip.forEach((path, entry) => {
    if (!entry.dir) entries.push({ path, size: entry._data ? entry._data.uncompressedSize : 0 })
  })
  zipEntries.value = entries
  // 预生成每个文件的下载 URL
  for (const e of zipEntries.value) {
    const blob = await zip.file(e.path).async('blob')
    e.url = URL.createObjectURL(blob)
  }
  addHistory({ type: '解压ZIP', count: entries.length, note: '已列出内部文件' })
  pushLog('ok', `解压完成，共 ${entries.length} 个文件`)
  ElMessage.success('解压完成，可逐个下载')
}

function run() {
  if (mode.value === 'md2html') return convertMd()
  if (mode.value === 'img') return convertImage()
  if (mode.value === 'pack') return packZip()
  if (mode.value === 'unpack') return unpackZip()
}
</script>

<template>
  <div>
    <div class="card-title">格式互转</div>
    <div class="card-desc">Markdown↔HTML、图片格式互转、多文件打包 / 解压 ZIP</div>

    <el-card class="block" shadow="never">
      <el-radio-group v-model="mode">
        <el-radio-button value="md2html">Markdown → HTML</el-radio-button>
        <el-radio-button value="img">图片格式互转</el-radio-button>
        <el-radio-button value="pack">多文件打包 ZIP</el-radio-button>
        <el-radio-button value="unpack">解压 ZIP</el-radio-button>
      </el-radio-group>
    </el-card>

    <el-card class="block" shadow="never">
      <template #header>文件选择</template>

      <template v-if="mode === 'pack'">
        <el-upload drag multiple :auto-upload="false" :on-change="onMultiChange" :on-remove="onMultiChange">
          <el-icon style="font-size: 40px; color: #c0c4cc"><Files /></el-icon>
          <div>选择多个文件打包为 ZIP</div>
        </el-upload>
      </template>

      <template v-else-if="mode === 'unpack'">
        <el-upload drag :auto-upload="false" :on-change="onFileChange" :limit="1" accept=".zip">
          <el-icon style="font-size: 40px; color: #c0c4cc"><FolderOpened /></el-icon>
          <div>上传 ZIP 文件进行解压</div>
        </el-upload>
      </template>

      <template v-else-if="mode === 'img'">
        <el-upload drag :auto-upload="false" :on-change="onFileChange" :limit="1" accept="image/*">
          <el-icon style="font-size: 40px; color: #c0c4cc"><Picture /></el-icon>
          <div>上传图片（png/jpg/webp）</div>
        </el-upload>
        <div style="margin-top: 12px">
          <span>目标格式：</span>
          <el-select v-model="imageTarget" style="width: 160px">
            <el-option label="PNG" value="image/png" />
            <el-option label="JPEG" value="image/jpeg" />
            <el-option label="WebP" value="image/webp" />
          </el-select>
        </div>
      </template>

      <template v-else>
        <el-upload drag :auto-upload="false" :on-change="onFileChange" :limit="1" accept=".md,.markdown">
          <el-icon style="font-size: 40px; color: #c0c4cc"><Document /></el-icon>
          <div>上传 Markdown 文件</div>
        </el-upload>
      </template>
    </el-card>

    <el-button type="primary" @click="run"><el-icon><Switch /></el-icon> 执行转换</el-button>

    <el-card class="block" shadow="never" v-if="zipEntries.length" header="ZIP 内部文件（可逐个下载）">
      <div v-for="e in zipEntries" :key="e.path" style="padding: 6px 0; border-bottom: 1px dashed #eee">
        <span style="font-family: monospace">{{ e.path }}</span>
        <span style="color: #909399; font-size: 12px; margin-left: 10px">{{ (e.size / 1024).toFixed(1) }} KB</span>
        <el-link type="primary" :href="e.url" :download="e.path" style="float: right">下载</el-link>
      </div>
    </el-card>
  </div>
</template>
