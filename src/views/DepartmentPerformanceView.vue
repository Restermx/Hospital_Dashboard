<template>
  <section class="module-page">
    <div v-if="error" class="panel panel--danger">{{ error }}</div>
    <template v-else-if="data">
      <section class="metric-grid">
        <MetricCard v-for="item in metricCards" :key="item.key" v-bind="item" />
      </section>

      <section class="page-grid">
        <BaseChart
          class="span-5"
          chart-id="department-ranking"
          title="科室收入排名图"
          subtitle="点击柱子可钻取到单个科室月度趋势"
          tooltip-text="点击排名条形即可切换到对应科室的钻取趋势。"
          :option="rankingOption"
          :height="360"
          @chart-click="handleDepartmentDrilldown"
        />
        <BaseChart class="span-7" title="门诊量 / 住院量对比图" subtitle="同月比较各科室业务量结构" tooltip-text="用于比较各科室的门诊与住院业务结构。" :option="visitCompareOption" :height="360" />

        <BaseChart class="span-6" title="手术量图" subtitle="按科室查看手术病例规模" :option="surgeryOption" />
        <BaseChart class="span-6" title="药占比 / 耗占比图" subtitle="识别科室成本结构差异" :option="costRatioOption" />

        <BaseChart class="span-8" title="综合绩效钻取趋势" :subtitle="`当前聚焦：${data.selectedDepartment || '全部科室'}`" tooltip-text="切换科室后，展示该科室跨月份收入与绩效得分变化。" :option="focusTrendOption" />
        <WarningPanel class="span-4" title="绩效预警标识" subtitle="查看聚焦科室与整体风险状态" tooltip-text="用于识别当前聚焦科室的绩效和住院效率风险。" :items="data.warnings" />

        <DataTable class="span-12" title="综合绩效得分与排名表" subtitle="科室筛选后明细表会同步收敛到单科室" :columns="columns" :rows="data.table">
          <template #performance_warning_flag="{ row }">
            <StatusTag :label="row.performance_warning_flag === 'Y' ? '预警' : '正常'" :tone="row.performance_warning_flag === 'Y' ? 'warning' : 'success'" />
          </template>
        </DataTable>

        <InsightPanel class="span-8" title="数据说明 / 指标口径" subtitle="帮助理解绩效、收入和风险含义" tooltip-text="用于说明综合绩效页的主要统计口径。" :items="definitionItems" />
        <ExportPanel class="span-4" file-prefix="科室绩效分析" chart-id="department-ranking" :rows="data.table" :summary-lines="summaryLines" />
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
import StatusTag from '../components/StatusTag.vue'
import WarningPanel from '../components/WarningPanel.vue'
import { useModuleData } from '../composables/useModuleData'
import { useDashboardStore } from '../stores/dashboard'
import { createBarSeries, createCategoryAxis, createLegend, createLineSeries, createValueAxis } from '../utils/chartOptions'
import { chartAxis, formatNumber, formatPercentAxis } from '../utils/formatters'

const store = useDashboardStore()
const { data, error } = useModuleData('dept-performance')

const metricCards = computed(() => [
  { ...(data.value?.kpis?.[0] || {}), tooltip: '纳入统计的科室范围为当前月份有绩效记录的科室。' },
  { ...(data.value?.kpis?.[1] || {}), tooltip: '当前聚焦科室支持通过筛选器或排名图点击切换。' },
  { ...(data.value?.kpis?.[2] || {}), tooltip: '科室收入用于衡量业务产出水平。' },
  { ...(data.value?.kpis?.[3] || {}), tooltip: '门诊量体现科室门诊服务负荷。' },
  { ...(data.value?.kpis?.[4] || {}), tooltip: '绩效得分为看板展示用综合评分。' },
  { ...(data.value?.kpis?.[5] || {}), tooltip: '预警科室数用于快速识别异常分布。' }
])

const rankingOption = computed(() => ({
  xAxis: createValueAxis((value) => `${(value / 10000).toFixed(0)}w`),
  yAxis: {
    type: 'category',
    data: (data.value?.ranking || []).map((item) => item.dept_name_std),
    axisTick: { show: false },
    axisLabel: { color: '#7b8ca5' },
    axisLine: { lineStyle: { color: '#dfe7f3' } }
  },
  series: [
    createBarSeries('科室收入', (data.value?.ranking || []).map((item) => item.dept_total_revenue), {
      label: { show: true, position: 'right', color: '#5f6f85' }
    })
  ]
}))

const visitCompareOption = computed(() => ({
  legend: createLegend(),
  xAxis: createCategoryAxis((data.value?.visitCompare || []).map((item) => item.dept_name_std)),
  yAxis: createValueAxis(),
  series: [
    createBarSeries('门诊量', (data.value?.visitCompare || []).map((item) => item.outpatient_visit_count)),
    createBarSeries('住院量', (data.value?.visitCompare || []).map((item) => item.admission_count))
  ]
}))

const surgeryOption = computed(() => ({
  xAxis: createCategoryAxis((data.value?.surgeryCompare || []).map((item) => item.dept_name_std)),
  yAxis: createValueAxis(),
  series: [createBarSeries('手术量', (data.value?.surgeryCompare || []).map((item) => item.surgery_case_count))]
}))

const costRatioOption = computed(() => ({
  legend: createLegend(),
  xAxis: createCategoryAxis((data.value?.costRatioCompare || []).map((item) => item.dept_name_std)),
  yAxis: createValueAxis((value) => formatPercentAxis(value)),
  series: [
    createBarSeries('药占比', (data.value?.costRatioCompare || []).map((item) => item.drug_cost_ratio), { stack: 'ratio' }),
    createBarSeries('耗占比', (data.value?.costRatioCompare || []).map((item) => item.material_cost_ratio), { stack: 'ratio' })
  ]
}))

const focusTrendOption = computed(() => ({
  legend: createLegend(),
  xAxis: createCategoryAxis(chartAxis(data.value?.focusTrend || [])),
  yAxis: [createValueAxis((value) => `${(value / 10000).toFixed(0)}w`), createValueAxis()],
  series: [
    createBarSeries('科室收入', (data.value?.focusTrend || []).map((item) => item.dept_total_revenue)),
    createLineSeries('绩效得分', (data.value?.focusTrend || []).map((item) => item.dept_performance_score), { yAxisIndex: 1 })
  ]
}))

function handleDepartmentDrilldown(params) {
  if (params?.name) {
    store.updateFilters({ department: params.name })
  }
}

const definitionItems = computed(() => [
  { label: '科室收入排名', text: '按当前月份科室总收入排序，可点击钻取。' },
  { label: '门诊量 / 住院量', text: '分别来自科室绩效主题表中的门诊和入院汇总字段。' },
  { label: '药占比 / 耗占比', text: '用于辅助识别成本结构差异，不直接代表利润高低。' },
  { label: '综合绩效得分', text: '用于看板展示的综合评分，配合风险标签做管理参考。' }
])

const summaryLines = computed(() => [
  '模块：科室绩效分析',
  `月份：${data.value?.selectedMonth || '-'}`,
  `聚焦科室：${data.value?.selectedDepartment || '全部科室'}`,
  `科室收入：${formatNumber(data.value?.focus?.dept_total_revenue)} 元`,
  `门诊量：${formatNumber(data.value?.focus?.outpatient_visit_count, 0)} 人次`,
  `住院量：${formatNumber(data.value?.focus?.admission_count, 0)} 人次`,
  `绩效得分：${formatNumber(data.value?.focus?.dept_performance_score)} 分`
])

const columns = [
  { key: 'dept_name_std', label: '科室' },
  { key: 'display_rank', label: '排名' },
  { key: 'outpatient_visit_count', label: '门诊量' },
  { key: 'admission_count', label: '住院量' },
  { key: 'surgery_case_count', label: '手术量' },
  { key: 'dept_total_revenue', label: '收入' },
  { key: 'drug_cost_ratio', label: '药占比', percent: true },
  { key: 'material_cost_ratio', label: '耗占比', percent: true },
  { key: 'dept_performance_score', label: '绩效得分' },
  { key: 'performance_warning_flag', label: '预警状态' }
]
</script>
