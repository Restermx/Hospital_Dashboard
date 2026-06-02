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
          class="span-4"
          chart-id="quality-inpatient-trend"
          title="住院病例总数趋势"
          subtitle="观察住院样本基数变化"
          tooltip-text="用于判断质量指标波动是否受病例总量变化影响。"
          :option="inpatientOption"
        />
        <BaseChart
          class="span-4"
          title="院感发生率图"
          subtitle="核心质量风险指标之一"
          tooltip-text="院感发生率 = 院感病例数 / 住院病例数。当前阈值按 5% 管理。"
          :option="infectionOption"
        />
        <WarningPanel
          class="span-4"
          title="质量事件预警标签"
          subtitle="快速识别本月质量风险程度"
          tooltip-text="当指标超过预设阈值时，标签会从正常切换到预警或严重。"
          :items="data.warnings"
        />

        <BaseChart
          class="span-4"
          title="ICU 转入率图"
          subtitle="重症转归风险变化"
          tooltip-text="ICU 转入率用于识别病情恶化或资源压力变化。"
          :option="icuOption"
        />
        <BaseChart
          class="span-4"
          title="非计划再手术率图"
          subtitle="手术质量追踪指标"
          tooltip-text="非计划再手术率反映术后风险和医疗过程质量。"
          :option="reoperationOption"
        />
        <BaseChart
          class="span-4"
          title="再入院率图"
          subtitle="观察出院后回流风险"
          tooltip-text="30 天再入院率可辅助识别治疗闭环和随访质量问题。"
          :option="readmissionOption"
        />

        <BaseChart
          class="span-4"
          title="超长住院病例数图"
          subtitle="住院效率与风险并看"
          tooltip-text="超长住院病例通常意味着病情复杂、流程迟滞或资源占用较高。"
          :option="overlongStayOption"
        />
        <InsightPanel
          class="span-4"
          title="预警阈值说明"
          subtitle="管理阈值用于识别重点关注项"
          tooltip-text="阈值用于辅助看板管理，不直接等同于医疗规范结论。"
          :items="thresholdItems"
        />
        <InsightPanel
          class="span-4"
          title="Top 风险项"
          subtitle="按当前月份相对风险优先展示"
          tooltip-text="风险项根据阈值偏离程度和事件规模排序。"
          :items="topRiskItems"
        />

        <InsightPanel
          class="span-8"
          title="数据说明 / 指标口径"
          subtitle="便于管理层快速理解指标定义"
          tooltip-text="该说明模块用于补充定义、数据来源与统计口径。"
          :items="definitionItems"
        />
        <ExportPanel
          class="span-4"
          file-prefix="医疗质量指标预警"
          chart-id="quality-inpatient-trend"
          :rows="data.table"
          :summary-lines="summaryLines"
        />

        <DataTable
          class="span-12"
          title="质量监测明细"
          subtitle="当前直接使用 dws_quality_monitor_month"
          :columns="columns"
          :rows="data.table"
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
import { createCategoryAxis, createLineSeries, createValueAxis } from '../utils/chartOptions'
import { chartAxis, formatPercentAxis, formatPercentValue, formatNumber, toSeries } from '../utils/formatters'

const { data, error } = useModuleData('quality-alert')

const metricCards = computed(() => [
  {
    ...data.value?.kpis?.[0],
    tooltip: '住院病例数是质量风险识别的基础样本规模。'
  },
  {
    ...data.value?.kpis?.[1],
    tooltip: '院感发生率越高，说明感染风险和管理压力越大。'
  },
  {
    ...data.value?.kpis?.[2],
    tooltip: 'ICU 转入率可用于观察病情转重与资源压力。'
  },
  {
    ...data.value?.kpis?.[3],
    tooltip: '非计划再手术率关注医疗过程质量与手术风险。'
  },
  {
    ...data.value?.kpis?.[4],
    tooltip: '30 天再入院率反映治疗闭环和出院质量。'
  },
  {
    ...data.value?.kpis?.[5],
    tooltip: '质量事件数汇总了当前月份的重点风险事件。'
  }
])

const inpatientOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.inpatientTrend || [])),
  yAxis: createValueAxis(),
  series: [createLineSeries('住院病例数', toSeries(data.value?.inpatientTrend || [], 'inpatient_case_count'), { areaStyle: { opacity: 0.08 } })]
}))

const infectionOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.infectionTrend || [])),
  yAxis: createValueAxis((value) => formatPercentAxis(value)),
  series: [createLineSeries('院感发生率', (data.value?.infectionTrend || []).map((item) => item.infection_rate))]
}))

const icuOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.icuTrend || [])),
  yAxis: createValueAxis((value) => formatPercentAxis(value)),
  series: [createLineSeries('ICU 转入率', (data.value?.icuTrend || []).map((item) => item.icu_transfer_rate))]
}))

const reoperationOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.reoperationTrend || [])),
  yAxis: createValueAxis((value) => formatPercentAxis(value)),
  series: [createLineSeries('非计划再手术率', (data.value?.reoperationTrend || []).map((item) => item.unplanned_reoperation_rate))]
}))

const readmissionOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.readmissionTrend || [])),
  yAxis: createValueAxis((value) => formatPercentAxis(value)),
  series: [createLineSeries('再入院率', (data.value?.readmissionTrend || []).map((item) => item.readmission_30d_rate))]
}))

const overlongStayOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.overlongStayTrend || [])),
  yAxis: createValueAxis(),
  series: [createLineSeries('超长住院病例数', toSeries(data.value?.overlongStayTrend || [], 'overlong_stay_count'))]
}))

const thresholdItems = computed(() => [
  { label: '院感发生率阈值', value: '5.00%', text: '超过阈值进入预警，超过阈值 120% 进入严重预警。' },
  { label: 'ICU 转入率阈值', value: '8.00%', text: '用于辅助识别病情转重和资源压力变化。' },
  { label: '再入院率阈值', value: '4.00%', text: '用于关注出院质量和后续随访闭环。' }
])

const topRiskItems = computed(() => {
  const selected = data.value?.selected || {}
  const items = [
    { label: '院感发生率', score: Number(selected.infection_rate || 0) / 0.05, value: formatPercentValue(selected.infection_rate) },
    { label: 'ICU 转入率', score: Number(selected.icu_transfer_rate || 0) / 0.08, value: formatPercentValue(selected.icu_transfer_rate) },
    { label: '再入院率', score: Number(selected.readmission_30d_rate || 0) / 0.04, value: formatPercentValue(selected.readmission_30d_rate) },
    { label: '非计划再手术率', score: Number(selected.unplanned_reoperation_rate || 0) / 0.02, value: formatPercentValue(selected.unplanned_reoperation_rate) }
  ]

  return items
    .sort((left, right) => right.score - left.score)
    .slice(0, 3)
    .map((item, index) => ({
      label: `风险 ${index + 1} · ${item.label}`,
      value: item.value,
      text: item.score >= 1.2 ? '已超过严重预警参考线。' : item.score >= 1 ? '已触达预警参考线。' : '当前仍处于正常区间。'
    }))
})

const definitionItems = computed(() => [
  { label: '数据来源', text: '当前页面直接使用 dws_quality_monitor_month。' },
  { label: '院感发生率', text: '院感病例数 / 住院病例总数，按月汇总。' },
  { label: '再入院率', text: '30 天内再入院病例数 / 住院病例总数，按月统计。' },
  { label: '超长住院病例数', text: '住院日超过治理规则阈值的病例数，用于关注流程效率与资源占用。' }
])

const summaryLines = computed(() => {
  const selected = data.value?.selected || {}
  return [
    `模块：医疗质量指标预警`,
    `月份：${data.value?.selectedMonth || '-'}`,
    `住院病例数：${formatNumber(selected.inpatient_case_count, 0)} 例`,
    `院感发生率：${formatPercentValue(selected.infection_rate)}`,
    `ICU 转入率：${formatPercentValue(selected.icu_transfer_rate)}`,
    `再入院率：${formatPercentValue(selected.readmission_30d_rate)}`,
    `质量事件数：${formatNumber(selected.quality_event_count, 0)} 例`
  ]
})

const columns = [
  { key: 'stat_month', label: '月份' },
  { key: 'inpatient_case_count', label: '住院病例数' },
  { key: 'infection_rate', label: '院感发生率', percent: true },
  { key: 'icu_transfer_rate', label: 'ICU 转入率', percent: true },
  { key: 'unplanned_reoperation_rate', label: '非计划再手术率', percent: true },
  { key: 'readmission_30d_rate', label: '再入院率', percent: true },
  { key: 'overlong_stay_count', label: '超长住院病例数' },
  { key: 'quality_event_count', label: '质量事件数' }
]
</script>
