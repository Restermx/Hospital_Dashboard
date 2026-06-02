const STATIC_DATA_ROOT = '/data'

const MODULE_NAMES = new Set([
  'hospital-overview',
  'dept-performance',
  'patient-flow',
  'quality-alert',
  'inventory',
  'finance',
  'governance-overview'
])

function requireMonth(params) {
  if (!params.month) {
    throw new Error('缺少静态数据月份')
  }
  return encodeURIComponent(params.month)
}

export function resolveStaticDataPath(path, params = {}, context = {}) {
  if (path === '/meta/filters') {
    return `${STATIC_DATA_ROOT}/filters.json`
  }

  if (path === '/meta/refresh-info') {
    return `${STATIC_DATA_ROOT}/refresh-info.json`
  }

  if (path === '/summary') {
    return `${STATIC_DATA_ROOT}/summary/${requireMonth(params)}.json`
  }

  const match = path.match(/^\/modules\/([a-z-]+)$/)
  if (!match || !MODULE_NAMES.has(match[1])) {
    throw new Error(`不支持的静态数据路径: ${path}`)
  }

  const moduleName = match[1]
  const month = requireMonth(params)
  if (moduleName !== 'dept-performance') {
    return `${STATIC_DATA_ROOT}/modules/${moduleName}/${month}.json`
  }

  if (!params.department) {
    return `${STATIC_DATA_ROOT}/modules/${moduleName}/${month}/all.json`
  }

  const departmentKey = context.departmentKeys?.[params.department]
  if (!departmentKey) {
    throw new Error(`未找到科室静态数据: ${params.department}`)
  }

  return `${STATIC_DATA_ROOT}/modules/${moduleName}/${month}/${departmentKey}.json`
}

export async function staticDataRequest(path, params = {}, context = {}) {
  const snapshotPath = resolveStaticDataPath(path, params, context)
  const response = await fetch(snapshotPath)

  if (!response.ok) {
    throw new Error(`静态数据加载失败: ${snapshotPath} (${response.status})`)
  }

  return response.json()
}
