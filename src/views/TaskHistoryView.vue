<script setup>
import { ref, watch, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { store, clearLogs, pushLog } from '../store.js'
import { downloadText } from '../utils/download.js'

const logBox = ref(null)
watch(
  () => store.logs.length,
  async () => {
    await nextTick()
    if (logBox.value) logBox.value.scrollTop = logBox.value.scrollHeight
  }
)

function exportCsv() {
  if (!store.histories.length) return ElMessage.warning('暂无历史记录')
  const header = '时间,类型,处理数量,备注\n'
  const rows = store.histories
    .map((h) => `"${h.time}","${h.type}",${h.count},"${h.note || ''}"`)
    .join('\n')
  // 加 UTF-8 BOM 防止 Excel 中文乱码
  downloadText('﻿' + header + rows, `处理历史_${Date.now()}.csv`, 'text/csv;charset=utf-8')
  pushLog('ok', '已导出处理历史 CSV')
  ElMessage.success('已导出 CSV')
}

function clear() {
  clearLogs()
  ElMessage.info('日志已清空')
}
</script>

<template>
  <div>
    <div class="card-title">任务 / 历史</div>
    <div class="card-desc">实时处理日志与历史记录留痕，支持结果清单导出</div>

    <el-card class="block" shadow="never" header="实时处理日志">
      <div class="log-box" ref="logBox">
        <div v-for="l in store.logs" :key="l.id">
          <span style="color: #6a737d">[{{ l.time }}]</span>
          <span :class="'log-' + l.level">{{ l.msg }}</span>
        </div>
        <div v-if="!store.logs.length" style="color: #6a737d">暂无日志，去其他模块执行任务吧～</div>
      </div>
      <el-button link type="info" style="margin-top: 8px" @click="clear">清空日志</el-button>
    </el-card>

    <el-card class="block" shadow="never" header="处理历史">
      <el-table :data="store.histories" style="width: 100%" empty-text="暂无历史记录">
        <el-table-column prop="time" label="时间" width="180" />
        <el-table-column prop="type" label="类型" width="140" />
        <el-table-column prop="count" label="数量" width="90" />
        <el-table-column prop="note" label="备注" />
      </el-table>
      <el-button type="primary" style="margin-top: 12px" :disabled="!store.histories.length" @click="exportCsv">
        <el-icon><Download /></el-icon> 导出历史 CSV
      </el-button>
    </el-card>
  </div>
</template>
