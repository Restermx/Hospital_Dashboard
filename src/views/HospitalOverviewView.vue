<template>
  <section class="module-page">
    <div v-if="error" class="panel panel--danger">{{ error }}</div>
    <template v-else-if="data">
      <section class="metric-grid">
        <MetricCard v-for="item in metricCards" :key="item.key" v-bind="item" />
      </section>

      <section class="page-grid">
        <BaseChart class="span-8" chart-id="overview-visit-trend" title="门急诊量趋势" subtitle="查看门诊、急诊随月份变化情况" tooltip-text="总览主图，用于感知医院前台流量变化。" :option="visitTrendOption" :height="320" />
        <WarningPanel class="span-4" title="总览预警展示" subtitle="聚焦本月关键运营信号" tooltip-text="结合患者负荷、候诊效率和收入增长等信号识别运营状态。" :items="data.warnings" />

        <BaseChart class="span-4" title="收入趋势图" subtitle="总收入逐月变化" :option="revenueTrendOption" />
        <BaseChart class="span-4" title="入院 / 出院对比" subtitle="观察住院流转与出院节奏" :option="admissionDischargeOption" />
        <BaseChart class="span-4" title="平均住院日趋势" subtitle="关注住院效率波动" :option="stayTrendOption" />

        <BaseChart class="span-4" title="收入结构图" subtitle="药品、耗材、服务、检查收入结构" tooltip-text="用于识别医院收入结构是否均衡。" :option="revenueMixOption" />
        <DataTable class="span-8" title="运营明细表" subtitle="支持从总览继续查看各月指标表现" :columns="columns" :rows="data.table" />

        <InsightPanel class="span-8" title="数据说明 / 指标口径" subtitle="帮助管理层理解总览卡片与趋势图" tooltip-text="用于补充核心指标的定义、范围和管理含义。" :items="definitionItems" />
        <ExportPanel class="span-4" file-prefix="医院运营总览" chart-id="overview-visit-trend" :rows="data.table" :summary-lines="summaryLines" />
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

const { data, error } = useModuleData('hospital-overview')

const metricCards = computed(() => [
  { ...(data.value?.kpis?.[0] || {}), tooltip: '门诊人次反映门诊服务总流量。' },
  { ...(data.value?.kpis?.[1] || {}), tooltip: '入院人数反映住院业务规模。' },
  { ...(data.value?.kpis?.[2] || {}), tooltip: '出院人数可辅助判断床位周转节奏。' },
  { ...(data.value?.kpis?.[3] || {}), tooltip: '总收入用于反映整体经营结果。' },
  { ...(data.value?.kpis?.[4] || {}), tooltip: '平均住院日用于判断住院效率。' },
  { ...(data.value?.kpis?.[5] || {}), tooltip: '床位使用指数高时通常意味着负荷偏高。' }
])

const visitTrendOption = computed(() => ({
  legend: createLegend(),
  xAxis: createCategoryAxis(chartAxis(data.value?.visitTrend || [])),
  yAxis: createValueAxis(),
  series: [
    createLineSeries('门诊量', toSeries(data.value?.visitTrend || [], 'outpatient_visit_count'), { areaStyle: { opacity: 0.08 } }),
    createLineSeries('急诊量', toSeries(data.value?.visitTrend || [], 'emergency_visit_count'))
  ]
}))

const revenueTrendOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.revenueTrend || [])),
  yAxis: createValueAxis((value) => `${(value / 10000).toFixed(0)}w`),
  series: [createLineSeries('总收入', toSeries(data.value?.revenueTrend || [], 'total_revenue'), { areaStyle: { opacity: 0.08 } })]
}))

const admissionDischargeOption = computed(() => ({
  legend: createLegend(),
  xAxis: createCategoryAxis(chartAxis(data.value?.admissionDischargeTrend || [])),
  yAxis: createValueAxis(),
  series: [
    createBarSeries('入院人数', toSeries(data.value?.admissionDischargeTrend || [], 'admission_count')),
    createBarSeries('出院人数', toSeries(data.value?.admissionDischargeTrend || [], 'discharge_count'))
  ]
}))

const stayTrendOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.stayTrend || [])),
  yAxis: createValueAxis((value) => `${value} 天`),
  series: [createLineSeries('平均住院日', toSeries(data.value?.stayTrend || [], 'avg_length_of_stay'))]
}))

const revenueMixOption = computed(() => createPieOption(data.value?.revenueMix || []))

const definitionItems = computed(() => [
  { label: '门急诊量', text: '门诊量和急诊量按月汇总，用于识别就诊入口变化。' },
  { label: '总收入', text: '总收入来自 ADS 总览表中的财务月度汇总字段。' },
  { label: '平均住院日', text: '平均住院日用于衡量住院效率和资源占用。' },
  { label: '总览预警', text: '当前预警综合参考候诊效率、患者负荷和收入增长等信号。' }
])

const summaryLines = computed(() => {
  const selected = data.value?.selected || {}
  return [
    '模块：医院运营总览',
    `月份：${data.value?.selectedMonth || '-'}`,
    `门诊人次：${formatNumber(selected.outpatient_visit_count, 0)}`,
    `急诊人次：${formatNumber(selected.emergency_visit_count, 0)}`,
    `入院人数：${formatNumber(selected.admission_count, 0)}`,
    `出院人数：${formatNumber(selected.discharge_count, 0)}`,
    `总收入：${formatNumber(selected.total_revenue)} 元`
  ]
})

const columns = [
  { key: 'stat_month', label: '月份' },
  { key: 'outpatient_visit_count', label: '门诊人次' },
  { key: 'emergency_visit_count', label: '急诊人次' },
  { key: 'admission_count', label: '入院人数' },
  { key: 'discharge_count', label: '出院人数' },
  { key: 'avg_length_of_stay', label: '平均住院日' },
  { key: 'total_revenue', label: '总收入' }
]
</script>
