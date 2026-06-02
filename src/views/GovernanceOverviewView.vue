<template>
  <section class="module-page">
    <div v-if="error" class="panel panel--danger">{{ error }}</div>
    <template v-else-if="data">
      <section class="metric-grid">
        <MetricCard
          v-for="item in metricCards"
          :key="item.key"
          v-bind="item"
        />
      </section>

      <section class="page-grid">
        <BaseChart
          class="span-8"
          chart-id="governance-issues"
          title="脏数据类型分布"
          subtitle="按问题类型查看清洗与治理压力"
          tooltip-text="基于 dwd_meta_cleaning_log 聚合得到的主要问题类型。"
          :option="issueOption"
          :height="340"
        />
        <WarningPanel
          class="span-4"
          title="Top 风险项列表"
          subtitle="优先关注出现频次更高的治理风险"
          tooltip-text="结合治理摘要中的质量规则计数排序。"
          :items="data.topRisks"
        />

        <BaseChart
          class="span-4"
          title="数据分层规模"
          subtitle="ODS / DWD / DWS / ADS 表数量与行数"
          tooltip-text="帮助快速感知各层加工规模与应用输出规模。"
          :option="layerOption"
        />
        <InsightPanel
          class="span-4"
          title="数据说明 / 指标口径"
          subtitle="治理数据的统计来源与口径说明"
          tooltip-text="用于说明治理模块指标从哪里来、怎么算。"
          :items="data.notes"
        />
        <ExportPanel
          class="span-4"
          file-prefix="数据治理与质量概览"
          chart-id="governance-issues"
          :rows="data.qualityTable"
          :summary-lines="summaryLines"
        />

        <DataTable
          class="span-6"
          title="质量概览明细"
          subtitle="关注缺失率、重复率与主键唯一率"
          :columns="qualityColumns"
          :rows="data.qualityTable"
        />
        <DataTable
          class="span-6"
          title="标准化与可分析比例"
          subtitle="映射覆盖率、标准化成功率和可分析比例"
          :columns="standardizationColumns"
          :rows="data.standardizationTable"
        />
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
import { createBarSeries, createCategoryAxis, createLegend, createValueAxis } from '../utils/chartOptions'
import { formatNumber, formatPercentValue } from '../utils/formatters'

const { data, error } = useModuleData('governance-overview')

const metricCards = computed(() =>
  (data.value?.kpis || []).map((item) => ({
    ...item,
    tooltip: `${item.label}用于快速评估当前数据治理成熟度。`
  }))
)

const issueOption = computed(() => ({
  xAxis: createValueAxis(),
  yAxis: {
    type: 'category',
    data: (data.value?.issueDistribution || []).map((item) => item.name),
    axisTick: { show: false },
    axisLabel: { color: '#7b8ca5' },
    axisLine: { lineStyle: { color: '#dfe7f3' } }
  },
  series: [
    createBarSeries('问题数量', (data.value?.issueDistribution || []).map((item) => item.value), {
      label: { show: true, position: 'right', color: '#5f6f85' }
    })
  ]
}))

const layerOption = computed(() => ({
  legend: createLegend(),
  xAxis: createCategoryAxis((data.value?.layerStats || []).map((item) => item.layer)),
  yAxis: [createValueAxis(), createValueAxis()],
  series: [
    createBarSeries('表数量', (data.value?.layerStats || []).map((item) => item.table_count)),
    createBarSeries('行数', (data.value?.layerStats || []).map((item) => item.row_count), { yAxisIndex: 1 })
  ]
}))

const summaryLines = computed(() => [
  `模块：数据治理与质量概览`,
  `月份：${data.value?.selectedMonth || '-'}`,
  `源数据表数量：${formatNumber(data.value?.kpis?.[0]?.value, 0)} 张`,
  `脏数据类型数：${formatNumber(data.value?.kpis?.[1]?.value, 0)} 类`,
  `映射成功率：${formatPercentValue(data.value?.kpis?.[2]?.value)}`,
  `主键唯一率：${formatPercentValue(data.value?.kpis?.[3]?.value)}`,
  `平均缺失率：${formatPercentValue(data.value?.kpis?.[4]?.value)}`,
  `可分析比例：${formatPercentValue(data.value?.kpis?.[5]?.value)}`
])

const qualityColumns = [
  { key: 'table_name', label: '表名' },
  { key: 'record_count', label: '记录数' },
  { key: 'missing_rate', label: '缺失率', percent: true },
  { key: 'duplicate_rate', label: '重复率', percent: true },
  { key: 'primary_key_uniqueness_rate', label: '主键唯一率', percent: true }
]

const standardizationColumns = [
  { key: 'table_name', label: '表名' },
  { key: 'record_count', label: '记录数' },
  { key: 'standardization_success_rate', label: '标准化成功率', percent: true },
  { key: 'mapping_coverage_rate', label: '映射成功率', percent: true },
  { key: 'anomaly_record_rate', label: '异常记录率', percent: true },
  { key: 'valid_for_analysis_rate', label: '可分析比例', percent: true }
]
</script>
