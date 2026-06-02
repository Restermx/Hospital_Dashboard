<template>
  <section class="module-page">
    <div v-if="error" class="panel panel--danger">{{ error }}</div>
    <template v-else-if="data">
      <section class="metric-grid">
        <MetricCard v-for="item in metricCards" :key="item.key" v-bind="item" />
      </section>

      <section class="page-grid">
        <BaseChart class="span-4" chart-id="finance-revenue-trend" title="总收入趋势图" subtitle="识别总收入月度变化" tooltip-text="用于观察总收入月度波动和拐点。" :option="revenueOption" />
        <BaseChart class="span-4" title="门诊 / 住院收入对比图" subtitle="比较两类收入结构" tooltip-text="用于比较门诊与住院两类收入的结构变化。" :option="incomeCompareOption" />
        <WarningPanel class="span-4" title="财务预警等级展示" subtitle="关注拒付、自费结构与整体财务状态" tooltip-text="结合拒付率、自费比例和整体预警等级快速识别风险。" :items="data.warnings" />

        <BaseChart class="span-4" title="收入结构图" subtitle="药品、耗材、服务、检查占比" :option="structureOption" />
        <BaseChart class="span-4" title="均次费用指标趋势" subtitle="门诊均次费用与住院次均费用" :option="costTrendOption" />
        <BaseChart class="span-4" title="医保拒付率 / 自费比例趋势图" subtitle="追踪财务风险指标" :option="riskTrendOption" />

        <BaseChart class="span-12" title="科室收入分布图" subtitle="辅助观察财务表现与科室业务贡献" :option="deptRevenueOption" :height="320" />
        <DataTable class="span-12" title="财务收益明细" subtitle="适合查看收入结构、费用水平与风险变化" :columns="columns" :rows="data.table" />

        <InsightPanel class="span-8" title="数据说明 / 指标口径" subtitle="帮助理解收入结构和财务风险指标" tooltip-text="用于补充财务看板中关键指标的定义和管理含义。" :items="definitionItems" />
        <ExportPanel class="span-4" file-prefix="财务收益分析" chart-id="finance-revenue-trend" :rows="data.table" :summary-lines="summaryLines" />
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
import { chartAxis, formatNumber, formatPercentAxis, formatPercentValue, toSeries } from '../utils/formatters'

const { data, error } = useModuleData('finance')

const metricCards = computed(() => [
  { ...(data.value?.kpis?.[0] || {}), tooltip: '总收入用于反映整体经营结果。' },
  { ...(data.value?.kpis?.[1] || {}), tooltip: '门诊收入体现门诊业务贡献。' },
  { ...(data.value?.kpis?.[2] || {}), tooltip: '住院收入体现住院业务贡献。' },
  { ...(data.value?.kpis?.[3] || {}), tooltip: '均次门诊费用用于观察门诊费用水平。' },
  { ...(data.value?.kpis?.[4] || {}), tooltip: '次均住院费用用于观察住院费用水平。' },
  { ...(data.value?.kpis?.[5] || {}), tooltip: '医保拒付率用于观察医保结算风险。' }
])

const revenueOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.revenueTrend || [])),
  yAxis: createValueAxis((value) => `${(value / 10000).toFixed(0)}w`),
  series: [createLineSeries('总收入', toSeries(data.value?.revenueTrend || [], 'total_revenue'), { areaStyle: { opacity: 0.08 } })]
}))

const incomeCompareOption = computed(() => ({
  legend: createLegend(),
  xAxis: createCategoryAxis(chartAxis(data.value?.incomeCompareTrend || [])),
  yAxis: createValueAxis((value) => `${(value / 10000).toFixed(0)}w`),
  series: [
    createBarSeries('门诊收入', toSeries(data.value?.incomeCompareTrend || [], 'outpatient_revenue')),
    createBarSeries('住院收入', toSeries(data.value?.incomeCompareTrend || [], 'inpatient_revenue'))
  ]
}))

const structureOption = computed(() => createPieOption(data.value?.structure || []))

const costTrendOption = computed(() => ({
  legend: createLegend(),
  xAxis: createCategoryAxis(chartAxis(data.value?.costTrend || [])),
  yAxis: createValueAxis(),
  series: [
    createLineSeries('均次门诊费用', toSeries(data.value?.costTrend || [], 'avg_cost_per_visit')),
    createLineSeries('次均住院费用', toSeries(data.value?.costTrend || [], 'avg_cost_per_admission'))
  ]
}))

const riskTrendOption = computed(() => ({
  legend: createLegend(),
  xAxis: createCategoryAxis(chartAxis(data.value?.riskTrend || [])),
  yAxis: createValueAxis((value) => formatPercentAxis(value)),
  series: [
    createLineSeries('医保拒付率', (data.value?.riskTrend || []).map((item) => item.insurance_reject_rate)),
    createLineSeries('自费比例', (data.value?.riskTrend || []).map((item) => item.self_pay_ratio))
  ]
}))

const definitionItems = computed(() => [
  { label: '总收入', text: '按月汇总门诊与住院收入，展示整体经营规模。' },
  { label: '均次费用', text: '用于辅助判断费用水平和患者负担变化。' },
  { label: '医保拒付率', text: '拒付金额 / 总收入，用于识别医保结算风险。' },
  { label: '自费比例', text: '自费金额 / 总收入，用于观察支付结构变化。' }
])

const summaryLines = computed(() => {
  const selected = data.value?.selected || {}
  return [
    '模块：财务收益分析',
    `月份：${data.value?.selectedMonth || '-'}`,
    `总收入：${formatNumber(selected.total_revenue)} 元`,
    `门诊收入：${formatNumber(selected.outpatient_revenue)} 元`,
    `住院收入：${formatNumber(selected.inpatient_revenue)} 元`,
    `医保拒付率：${formatPercentValue(selected.insurance_reject_rate)}`,
    `自费比例：${formatPercentValue(selected.self_pay_ratio)}`
  ]
})

const deptRevenueOption = computed(() => ({
  xAxis: createCategoryAxis((data.value?.deptRevenue || []).map((item) => item.dept_name_std)),
  yAxis: createValueAxis((value) => `${(value / 10000).toFixed(0)}w`),
  series: [createBarSeries('科室收入', (data.value?.deptRevenue || []).map((item) => item.dept_total_revenue))]
}))

const columns = [
  { key: 'stat_month', label: '月份' },
  { key: 'total_revenue', label: '总收入' },
  { key: 'outpatient_revenue', label: '门诊收入' },
  { key: 'inpatient_revenue', label: '住院收入' },
  { key: 'avg_cost_per_visit', label: '均次门诊费用' },
  { key: 'avg_cost_per_admission', label: '次均住院费用' },
  { key: 'insurance_reject_rate', label: '医保拒付率', percent: true },
  { key: 'self_pay_ratio', label: '自费比例', percent: true }
]
</script>
