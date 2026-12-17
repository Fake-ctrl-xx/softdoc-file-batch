<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import JSZip from 'jszip'
import { pushLog, addHistory } from '../store.js'
import { readFileAsArrayBuffer, downloadBlob } from '../utils/download.js'

const fileList = ref([])
const form = ref({
  prefix: '',
  suffix: '',
  seqEnabled: false,
  seqStart: 1,
  seqPad: 3,
  seqPos: 'prefix',
  tsEnabled: false,
  find: '',
  replace: '',
  useRegex: false,
  newExt: ''
})

function onChange(file, list) {
  fileList.value = list
}
function onRemove(file, list) {
  fileList.value = list
}

const files = computed(() => fileList.value.map((f) => f.raw || f).filter(Boolean))

function splitName(name) {
  const i = name.lastIndexOf('.')
  if (i <= 0) return { base: name, ext: '' }
  return { base: name.slice(0, i), ext: name.slice(i) }
}

function fmtTs() {
  const d = new Date()
  const p = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}_${p(d.getHours())}${p(
    d.getMinutes()
  )}${p(d.getSeconds())}`
}

function replaceIn(str, find, replace, useRegex) {
  if (!find) return str
  if (useRegex) {
    try {
      return str.replace(new RegExp(find, 'g'), replace)
    } catch (e) {
      return str
    }
  }
  return str.split(find).join(replace)
}

function computeNewName(file, idx) {
  const { base, ext } = splitName(file.name)
  let name = replaceIn(base, form.value.find, form.value.replace, form.value.useRegex)
  let head = form.value.prefix || ''
  let tail = form.value.suffix || ''
  if (form.value.seqEnabled) {
    const num = String(form.value.seqStart + idx).padStart(form.value.seqPad, '0')
    if (form.value.seqPos === 'prefix') head += num
    else tail = num + tail
  }
  if (form.value.tsEnabled) head += fmtTs()
  let newExt = ext
  if (form.value.newExt) {
    newExt = form.value.newExt.startsWith('.') ? form.value.newExt : '.' + form.value.newExt
  }
  return head + name + tail + newExt
}

const previewPairs = computed(() =>
  files.value.map((f, i) => ({ old: f.name, new: computeNewName(f, i) }))
)

async function execute() {
  if (!files.value.length) {
    ElMessage.warning('请先上传文件')
    return
  }
  const zip = new JSZip()
  pushLog('info', `开始批量重命名，共 ${files.value.length} 个文件`)
  for (let i = 0; i < files.value.length; i++) {
    const f = files.value[i]
    const newName = computeNewName(f, i)
    const buf = await readFileAsArrayBuffer(f)
    zip.file(newName, buf)
    pushLog('info', `${f.name}  →  ${newName}`)
  }
  const blob = await zip.generateAsync({ type: 'blob' })
  downloadBlob(blob, `renamed_${Date.now()}.zip`)
  addHistory({ type: '批量重命名', count: files.value.length, note: '已打包下载 renamed.zip' })
  pushLog('ok', '重命名完成，已生成 zip 下载')
  ElMessage.success('已完成，请查收 zip 包')
}
</script>

<template>
  <div>
    <div class="card-title">批量重命名</div>
    <div class="card-desc">上传文件 → 配置命名规则 → 预览新旧名对照 → 一键打包下载</div>

    <el-card class="block" shadow="never">
      <el-upload
        drag
        multiple
        :auto-upload="false"
        :on-change="onChange"
        :on-remove="onRemove"
        :file-list="fileList"
      >
        <el-icon style="font-size: 40px; color: #c0c4cc"><UploadFilled /></el-icon>
        <div>将文件拖到此处，或<em style="color: #409eff">点击上传</em></div>
      </el-upload>
      <div style="margin-top: 8px; color: #909399; font-size: 13px">
        已选择 {{ files.length }} 个文件
      </div>
    </el-card>

    <el-card class="block" shadow="never">
      <template #header>命名规则配置</template>
      <el-form :model="form" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="前缀">
              <el-input v-model="form.prefix" placeholder="如 photo_" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="后缀">
              <el-input v-model="form.suffix" placeholder="如 _final" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="序号填充">
          <el-switch v-model="form.seqEnabled" />
          <template v-if="form.seqEnabled">
            <span style="margin-left: 12px">起始</span>
            <el-input-number v-model="form.seqStart" :min="0" :controls="false" style="width: 80px; margin-left: 6px" />
            <span style="margin-left: 12px">位数</span>
            <el-input-number v-model="form.seqPad" :min="1" :max="9" :controls="false" style="width: 80px; margin-left: 6px" />
            <el-radio-group v-model="form.seqPos" style="margin-left: 16px">
              <el-radio value="prefix">置于前</el-radio>
              <el-radio value="suffix">置于后</el-radio>
            </el-radio-group>
          </template>
        </el-form-item>

        <el-form-item label="时间戳">
          <el-switch v-model="form.tsEnabled" />
          <span style="margin-left: 12px; color: #909399; font-size: 12px">格式 YYYYMMDD_HHmmss，置于最前</span>
        </el-form-item>

        <el-form-item label="查找 / 替换">
          <el-input v-model="form.find" placeholder="查找内容" style="width: 220px" />
          <span style="margin: 0 8px">→</span>
          <el-input v-model="form.replace" placeholder="替换为" style="width: 220px" />
          <el-checkbox v-model="form.useRegex" style="margin-left: 12px">正则</el-checkbox>
        </el-form-item>

        <el-form-item label="扩展名修正">
          <el-input v-model="form.newExt" placeholder="如 .jpg / jpg" style="width: 200px" />
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="block" shadow="never" v-if="previewPairs.length">
      <template #header>新旧名称预览（前 50 项）</template>
      <div class="name-pair" v-for="(p, i) in previewPairs.slice(0, 50)" :key="i">
        <span class="old">{{ p.old }}</span>
        <span class="arrow">→</span>
        <span class="new">{{ p.new }}</span>
      </div>
    </el-card>

    <el-button type="primary" :disabled="!files.length" @click="execute">
      <el-icon><Check /></el-icon> 执行重命名并下载
    </el-button>
  </div>
</template>
