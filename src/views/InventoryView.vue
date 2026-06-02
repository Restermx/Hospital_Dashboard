<template>
  <section class="module-page">
    <div v-if="error" class="panel panel--danger">{{ error }}</div>
    <template v-else-if="data">
      <section class="metric-grid">
        <MetricCard v-for="item in metricCards" :key="item.key" v-bind="item" />
      </section>

      <section class="page-grid">
        <BaseChart class="span-4" chart-id="inventory-value-trend" title="库存总额趋势图" subtitle="库存资金占用随时间变化" tooltip-text="帮助观察库存资金占用变化与异常波动。" :option="inventoryValueOption" />
        <BaseChart class="span-4" title="总出库量趋势图" subtitle="观察物资消耗节奏" tooltip-text="总出库量反映物资整体消耗节奏。" :option="outboundOption" />
        <WarningPanel class="span-4" title="库存预警等级展示" subtitle="低库存、周转、效期风险提示" tooltip-text="用于快速定位库存、周转和效期风险。" :items="data.warnings" />

        <BaseChart class="span-4" title="周转天数趋势图" subtitle="评估库存周转效率" :option="turnoverOption" />
        <BaseChart class="span-4" title="低库存 / 临期 / 负库存预警图" subtitle="多类预警同时查看" :option="alertOption" />
        <BaseChart class="span-4" title="高值耗材 / 试剂 / 药品消耗对比图" subtitle="结构化观察主要消耗类型" :option="consumeMixOption" />

        <DataTable class="span-12" title="库存管理明细" subtitle="支持查看库存总额、周转天数和风险项变化" :columns="columns" :rows="data.table" />

        <InsightPanel class="span-8" title="数据说明 / 指标口径" subtitle="帮助理解库存风险和消耗结构" tooltip-text="用于说明库存总额、预警项和消耗结构指标。" :items="definitionItems" />
        <ExportPanel class="span-4" file-prefix="物资库存管理" chart-id="inventory-value-trend" :rows="data.table" :summary-lines="summaryLines" />
      </section>
    </template>
  </section>
</template>

<script setup>
import { computed } from 'vue'

import BaseChart from '../components/BaseChart.vue'
import DataTable from '../components/DataTable.vue'
import ExportPanel from '../components/ExportPanel.vue'
import InsightPanel from '../components/InsightPanel.vue'
import MetricCard from '../components/MetricCard.vue'
import WarningPanel from '../components/WarningPanel.vue'
import { useModuleData } from '../composables/useModuleData'
import { createBarSeries, createCategoryAxis, createLegend, createLineSeries, createPieOption, createValueAxis } from '../utils/chartOptions'
import { chartAxis, formatNumber, toSeries } from '../utils/formatters'

const { data, error } = useModuleData('inventory')

const metricCards = computed(() => [
  { ...(data.value?.kpis?.[0] || {}), tooltip: '库存总额用于衡量库存资金占用。' },
  { ...(data.value?.kpis?.[1] || {}), tooltip: '总出库量用于识别消耗水平变化。' },
  { ...(data.value?.kpis?.[2] || {}), tooltip: '周转天数越高，说明库存周转越慢。' },
  { ...(data.value?.kpis?.[3] || {}), tooltip: '低库存预警用于识别补货压力。' },
  { ...(data.value?.kpis?.[4] || {}), tooltip: '临期预警用于关注效期风险。' },
  { ...(data.value?.kpis?.[5] || {}), tooltip: '负库存通常提示出入库口径或流程异常。' }
])

const inventoryValueOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.inventoryValueTrend || [])),
  yAxis: createValueAxis((value) => `${(value / 10000).toFixed(0)}w`),
  series: [createLineSeries('库存总额', toSeries(data.value?.inventoryValueTrend || [], 'total_ending_stock_value'), { areaStyle: { opacity: 0.08 } })]
}))

const outboundOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.outboundTrend || [])),
  yAxis: createValueAxis(),
  series: [createBarSeries('总出库量', toSeries(data.value?.outboundTrend || [], 'total_outbound_qty'))]
}))

const turnoverOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.turnoverTrend || [])),
  yAxis: createValueAxis((value) => `${value} 天`),
  series: [createLineSeries('周转天数', toSeries(data.value?.turnoverTrend || [], 'avg_monthly_turnover_days'))]
}))

const alertOption = computed(() => ({
  legend: createLegend(),
  xAxis: createCategoryAxis(chartAxis(data.value?.alertTrend || [])),
  yAxis: createValueAxis(),
  series: [
    createBarSeries('低库存', toSeries(data.value?.alertTrend || [], 'stock_alert_count'), { stack: 'alert' }),
    createBarSeries('临期', toSeries(data.value?.alertTrend || [], 'expiry_alert_count'), { stack: 'alert' }),
    createBarSeries('负库存', toSeries(data.value?.alertTrend || [], 'negative_stock_count'), { stack: 'alert' })
  ]
}))

const consumeMixOption = computed(() => createPieOption(data.value?.consumeMix || []))

const definitionItems = computed(() => [
  { label: '库存总额', text: '库存月末结存价值，用于衡量库存占用资金。' },
  { label: '周转天数', text: '用于评估库存周转效率和备货合理性。' },
  { label: '低库存 / 临期 / 负库存', text: '三类预警用于识别补货、效期和数据流程风险。' },
  { label: '消耗结构', text: '当前以高值耗材、检测试剂和药品三类展示主要消耗结构。' }
])

const summaryLines = computed(() => {
  const selected = data.value?.selected || {}
  return [
    '模块：物资库存管理',
    `月份：${data.value?.selectedMonth || '-'}`,
    `库存总额：${formatNumber(selected.total_ending_stock_value)} 元`,
    `总出库量：${formatNumber(selected.total_outbound_qty, 0)} 件`,
    `周转天数：${formatNumber(selected.avg_monthly_turnover_days)} 天`,
    `低库存预警：${formatNumber(selected.stock_alert_count, 0)} 项`,
    `临期预警：${formatNumber(selected.expiry_alert_count, 0)} 项`
  ]
})

const columns = [
  { key: 'stat_month', label: '月份' },
  { key: 'total_ending_stock_value', label: '库存总额' },
  { key: 'total_outbound_qty', label: '总出库量' },
  { key: 'avg_monthly_turnover_days', label: '周转天数' },
  { key: 'stock_alert_count', label: '低库存预警' },
  { key: 'expiry_alert_count', label: '临期预警' },
  { key: 'negative_stock_count', label: '负库存' }
]
</script>
