<template>
  <section class="panel export-panel">
    <header class="chart-panel__header">
      <div class="info-panel__title">
        <h3>报表导出区</h3>
        <InfoTooltip text="支持导出当前主图 PNG、当前数据表 CSV 和本月摘要 TXT。" />
      </div>
      <p>{{ subtitle }}</p>
    </header>

    <div class="export-panel__actions">
      <button class="export-button" @click="exportChartPng">导出主图 PNG</button>
      <button class="export-button" @click="exportTableCsv">导出数据 CSV</button>
      <button class="export-button" @click="exportSummaryTxt">导出月份摘要</button>
    </div>
  </section>
</template>

<script setup>
import InfoTooltip from './InfoTooltip.vue'
import { getChart } from '../utils/chartRegistry'

const props = defineProps({
  filePrefix: { type: String, required: true },
  chartId: { type: String, default: '' },
  rows: { type: Array, default: () => [] },
  summaryLines: { type: Array, default: () => [] },
  subtitle: { type: String, default: '导出当前页主图、数据表和月份摘要。' }
})

function downloadBlob(blob, fileName) {
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = fileName
  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(url)
}

function exportChartPng() {
  const chart = getChart(props.chartId)
  if (!chart) {
    return
  }
  const dataUrl = chart.getDataURL({
    type: 'png',
    pixelRatio: 2,
    backgroundColor: '#ffffff'
  })
  const link = document.createElement('a')
  link.href = dataUrl
  link.download = `${props.filePrefix}.png`
  document.body.appendChild(link)
  link.click()
  link.remove()
}

function exportTableCsv() {
  if (!props.rows.length) {
    return
  }
  const headers = Object.keys(props.rows[0])
  const csv = [
    headers.join(','),
    ...props.rows.map((row) =>
      headers
        .map((header) => {
          const value = row[header] ?? ''
          const text = String(value).replaceAll('"', '""')
          return `"${text}"`
        })
        .join(',')
    )
  ].join('\n')
  downloadBlob(new Blob([`\ufeff${csv}`], { type: 'text/csv;charset=utf-8;' }), `${props.filePrefix}.csv`)
}

function exportSummaryTxt() {
  const summary = props.summaryLines.join('\n')
  downloadBlob(new Blob([summary], { type: 'text/plain;charset=utf-8;' }), `${props.filePrefix}-summary.txt`)
}
</script>
