import { reactive } from 'vue'

// 全局共享状态：处理历史 + 实时日志（软著「任务队列 + 日志 + 历史」模块的数据源）
export const store = reactive({
  histories: [], // { id, time, type, count, note }
  logs: [] // { id, time, level, msg }
})

let hid = 1
export function addHistory(record) {
  store.histories.unshift({
    id: hid++,
    time: new Date().toLocaleString('zh-CN'),
    ...record
  })
  if (store.histories.length > 200) store.histories.pop()
}

let lid = 1
export function pushLog(level, msg) {
  store.logs.push({
    id: lid++,
    time: new Date().toLocaleTimeString('zh-CN'),
    level,
    msg
  })
  if (store.logs.length > 600) store.logs.splice(0, store.logs.length - 600)
}

export function clearLogs() {
  store.logs = []
}
