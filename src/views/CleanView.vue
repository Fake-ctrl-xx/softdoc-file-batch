<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { pushLog, addHistory } from '../store.js'
import { readFileAsText, downloadText } from '../utils/download.js'

const file = ref(null)
const original = ref('')
const result = ref('')
const form = ref({
  removeBlankLines: true,
  trimSpace: false,
  removeLineComment: false,
  removeBlockComment: false,
  fixGbk: false,
  rules: [{ find: '', replace: '' }]
})

function onFileChange(uploadFile) {
  file.value = uploadFile.raw
  original.value = ''
  result.value = ''
}

function removeLineComments(text) {
  return text
    .split(/\r?\n/)
    .map((line) => line.replace(/\/\/.*$/, '').replace(/#.*$/, ''))
    .join('\n')
}

function removeBlockComments(text) {
  return text.replace(/\/\*[\s\S]*?\*\//g, '')
}

async function preview() {
  if (!file.value) {
    ElMessage.warning('请先上传文本文件')
    return
  }
  let text = await readFileAsText(file.value, form.value.fixGbk ? 'gbk' : 'utf-8')
  original.value = text

  const lines = text.split(/\r?\n/)
  const out = []
  for (const line of lines) {
    if (form.value.removeBlankLines && line.trim() === '') continue
    out.push(form.value.trimSpace ? line.trim() : line)
  }
  text = out.join('\n')
  if (form.value.removeLineComment) text = removeLineComments(text)
  if (form.value.removeBlockComment) text = removeBlockComments(text)
  for (const r of form.value.rules) {
    if (r.find) text = text.split(r.find).join(r.replace)
  }
  result.value = text
  pushLog('info', `文本清洗预览完成，原 ${original.value.length} 字符 → 后 ${result.value.length} 字符`)
}

function download() {
  if (!result.value) {
    ElMessage.warning('请先执行预览')
    return
  }
  const name = (file.value?.name || 'text') + '.cleaned.txt'
  downloadText(result.value, name)
  addHistory({ type: '文本清洗', count: 1, note: `输出 ${result.value.length} 字符` })
  pushLog('ok', `已下载清洗结果：${name}`)
  ElMessage.success('已下载清洗后的文件')
}

function addRule() {
  form.value.rules.push({ find: '', replace: '' })
}
function delRule(i) {
  form.value.rules.splice(i, 1)
}

const stats = computed(() => ({
  orig: original.value.length,
  res: result.value.length,
  diff: original.value.length - result.value.length
}))
</script>

<template>
  <div>
    <div class="card-title">文本 / 文档清洗</div>
    <div class="card-desc">去空行、去注释、GBK→UTF-8 编码修复、批量关键词替换，预览后一键下载</div>

    <el-card class="block" shadow="never">
      <el-upload drag :auto-upload="false" :on-change="onFileChange" :show-file-list="true" :limit="1">
        <el-icon style="font-size: 40px; color: #c0c4cc"><Document /></el-icon>
        <div>上传文本文件（txt / md / csv / html 等）</div>
      </el-upload>
    </el-card>

    <el-card class="block" shadow="never">
      <template #header>清洗规则</template>
      <el-form :model="form" label-width="130px">
        <el-form-item label="去多余空行">
          <el-switch v-model="form.removeBlankLines" />
        </el-form-item>
        <el-form-item label="删除首尾空白">
          <el-switch v-model="form.trimSpace" />
        </el-form-item>
        <el-form-item label="去除 // # 注释">
          <el-switch v-model="form.removeLineComment" />
        </el-form-item>
        <el-form-item label="去除 /* */ 块注释">
          <el-switch v-model="form.removeBlockComment" />
        </el-form-item>
        <el-form-item label="编码修复 GBK→UTF8">
          <el-switch v-model="form.fixGbk" />
          <span style="margin-left: 10px; color: #909399; font-size: 12px">用于修复中文乱码文件</span>
        </el-form-item>

        <el-form-item label="批量替换规则">
          <div style="width: 100%">
            <div v-for="(r, i) in form.rules" :key="i" style="display: flex; align-items: center; margin-bottom: 8px">
              <el-input v-model="r.find" placeholder="查找" style="width: 220px" />
              <span style="margin: 0 8px">→</span>
              <el-input v-model="r.replace" placeholder="替换为" style="width: 220px" />
              <el-button link type="danger" style="margin-left: 8px" @click="delRule(i)" :disabled="form.rules.length === 1">删除</el-button>
            </div>
            <el-button link type="primary" @click="addRule">+ 添加规则</el-button>
          </div>
        </el-form-item>
      </el-form>
      <el-button type="primary" @click="preview"><el-icon><View /></el-icon> 预览清洗结果</el-button>
    </el-card>

    <el-row :gutter="16" v-if="original">
      <el-col :span="12">
        <el-card shadow="never" header="原文">
          <el-input type="textarea" :model-value="original" :rows="12" readonly />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="never" :header="`清洗后（${stats.res} 字符，减少 ${stats.diff}）`">
          <el-input type="textarea" :model-value="result" :rows="12" readonly />
        </el-card>
      </el-col>
    </el-row>

    <el-button type="success" style="margin-top: 16px" :disabled="!result" @click="download">
      <el-icon><Download /></el-icon> 下载清洗结果
    </el-button>
  </div>
</template>
