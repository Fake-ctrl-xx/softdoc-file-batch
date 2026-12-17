<script setup>
import { ref, computed } from 'vue'
import RenameView from './views/RenameView.vue'
import CleanView from './views/CleanView.vue'
import ConvertView from './views/ConvertView.vue'
import TaskHistoryView from './views/TaskHistoryView.vue'

const views = {
  rename: RenameView,
  clean: CleanView,
  convert: ConvertView,
  history: TaskHistoryView
}

const active = ref('rename')
const currentView = computed(() => views[active.value])

const menus = [
  { index: 'rename', label: '批量重命名', icon: 'EditPen' },
  { index: 'clean', label: '文本清洗', icon: 'Document' },
  { index: 'convert', label: '格式互转', icon: 'Switch' },
  { index: 'history', label: '任务 / 历史', icon: 'Files' }
]

function onSelect(index) {
  active.value = index
}
</script>

<template>
  <div>
    <header class="app-header">
      <span class="logo">轻整</span>
      <span class="subtitle">智能文件批量处理系统</span>
      <span class="spacer"></span>
      <span class="version-tag">V1.0.0</span>
    </header>

    <div class="app-body">
      <aside class="app-side">
        <el-menu :default-active="active" @select="onSelect" style="border-right: none">
          <el-menu-item v-for="m in menus" :key="m.index" :index="m.index">
            <el-icon><component :is="m.icon" /></el-icon>
            <span>{{ m.label }}</span>
          </el-menu-item>
        </el-menu>
      </aside>

      <main class="app-main">
        <component :is="currentView" />
      </main>
    </div>
    <footer class="app-footer">
      © 2026 轻整·智能文件批量处理系统　|　纯本地处理，文件不外传　|　原创软件
    </footer>
  </div>
</template>
