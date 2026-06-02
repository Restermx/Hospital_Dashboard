<template>
  <section class="panel chart-panel">
    <header class="chart-panel__header">
      <div class="info-panel__title">
        <h3>{{ title }}</h3>
        <InfoTooltip v-if="tooltipText" :text="tooltipText" />
      </div>
      <p v-if="subtitle">{{ subtitle }}</p>
    </header>
    <div ref="chartRef" class="chart" :style="{ height: `${height}px` }"></div>
  </section>
</template>

<script setup>
import { BarChart, LineChart, PieChart } from 'echarts/charts'
import { GridComponent, LegendComponent, TooltipComponent } from 'echarts/components'
import { init, use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'

import InfoTooltip from './InfoTooltip.vue'
import { registerChart, unregisterChart } from '../utils/chartRegistry'

use([BarChart, LineChart, PieChart, GridComponent, LegendComponent, TooltipComponent, CanvasRenderer])

const emit = defineEmits(['chart-click'])

const props = defineProps({
  title: { type: String, required: true },
  subtitle: { type: String, default: '' },
  option: { type: Object, required: true },
  height: { type: Number, default: 300 },
  chartId: { type: String, default: '' },
  tooltipText: { type: String, default: '' }
})

const chartRef = ref(null)
let chartInstance

function resizeChart() {
  chartInstance?.resize()
}

function renderChart() {
  if (!chartRef.value) {
    return
  }
  if (!chartInstance) {
    chartInstance = init(chartRef.value)
    chartInstance.on('click', (params) => emit('chart-click', params))
    window.addEventListener('resize', resizeChart)
  }
  chartInstance.setOption(
    {
      color: ['#5b8ff9', '#5ad8a6', '#5d7092', '#f6bd16', '#e8684a', '#6dc8ec', '#9270ca'],
      textStyle: {
        fontFamily: '"Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif'
      },
      grid: {
        top: 56,
        left: 26,
        right: 20,
        bottom: 26,
        containLabel: true
      },
      tooltip: {
        backgroundColor: '#ffffff',
        borderColor: '#dfe7f3',
        textStyle: {
          color: '#425466'
        },
        valueFormatter(value) {
          return typeof value === 'number' ? value.toLocaleString('zh-CN', { maximumFractionDigits: 2 }) : value
        }
      },
      animationDuration: 700,
      animationDurationUpdate: 450,
      animationEasing: 'cubicOut',
      ...props.option
    },
    true
  )
  registerChart(props.chartId, chartInstance)
}

onMounted(renderChart)

watch(
  () => props.option,
  () => renderChart(),
  { deep: true }
)

onBeforeUnmount(() => {
  window.removeEventListener('resize', resizeChart)
  unregisterChart(props.chartId)
  chartInstance?.dispose()
})
</script>
