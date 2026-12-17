// 浏览器端文件下载与文本导出的通用工具

export function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

export function downloadText(text, filename, mime = 'text/plain;charset=utf-8') {
  downloadBlob(new Blob([text], { type: mime }), filename)
}

// 从 File 读取为文本，可指定编码（支持 gbk 解码，用于乱码修复）
export function readFileAsText(file, encoding = 'utf-8') {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(reader.result)
    reader.onerror = reject
    try {
      reader.readAsText(file, encoding)
    } catch (e) {
      // 部分浏览器对 gbk 需要 TextDecoder 兜底
      const fr = new FileReader()
      fr.onload = () => {
        try {
          const buffer = new Uint8Array(fr.result)
          const decoded = new TextDecoder(encoding).decode(buffer)
          resolve(decoded)
        } catch (err) {
          reject(err)
        }
      }
      fr.onerror = reject
      fr.readAsArrayBuffer(file)
    }
  })
}

export function readFileAsArrayBuffer(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(reader.result)
    reader.onerror = reject
    reader.readAsArrayBuffer(file)
  })
}

export function readFileAsDataURL(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(reader.result)
    reader.onerror = reject
    reader.readAsDataURL(file)
  })
}
