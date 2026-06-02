export function chartAxis(rows, key = 'stat_month') {
  return rows.map((row) => row[key])
}

export function toSeries(rows, key) {
  return rows.map((row) => row[key])
}

export function formatPercentAxis(value, digits = 2) {
  return `${(Number(value || 0) * 100).toFixed(digits)}%`
}

export function formatPercentValue(value, digits = 2) {
  return `${(Number(value || 0) * 100).toFixed(digits)}%`
}

export function formatNumber(value, digits = 2) {
  return Number(value || 0).toLocaleString('zh-CN', { maximumFractionDigits: digits })
}
