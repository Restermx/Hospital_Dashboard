<template>
  <section class="module-page">
    <div v-if="error" class="panel panel--danger">{{ error }}</div>
    <template v-else-if="data">
      <section class="metric-grid">
        <MetricCard v-for="item in metricCards" :key="item.key" v-bind="item" />
      </section>

      <section class="page-grid">
        <BaseChart class="span-4" chart-id="patient-registration-trend" title="挂号总量趋势" subtitle="看整体门诊入口流量" tooltip-text="挂号总量用于识别患者入口流量变化。" :option="registrationOption" />
        <BaseChart class="span-4" title="复诊率趋势" subtitle="观察复诊变化和患者黏性" tooltip-text="复诊率越高，通常意味着持续复诊或随访强度更高。" :option="revisitOption" />
        <WarningPanel class="span-4" title="流量压力等级展示" subtitle="识别排队、复诊与整体流量压力" tooltip-text="用于辅助判断排队效率与患者流量压力。" :items="data.warnings" />

        <BaseChart class="span-4" title="排队时长趋势" subtitle="门诊排队效率波动" :option="queueOption" />
        <BaseChart class="span-4" title="候诊时长趋势" subtitle="医生接诊前等待压力" :option="consultOption" />
        <BaseChart class="span-4" title="门诊转住院率图" subtitle="跟踪转住院效率" :option="conversionOption" />

        <DataTable class="span-12" title="患者流动态明细" subtitle="可结合月份继续分析挂号量、等待时长与流程效率" :columns="columns" :rows="data.table">
          <template #wait_time_warning_flag="{ row }">
            <StatusTag :label="row.wait_time_warning_flag === 'Y' ? '预警' : '正常'" :tone="row.wait_time_warning_flag === 'Y' ? 'warning' : 'success'" />
          </template>
        </DataTable>

        <InsightPanel class="span-8" title="数据说明 / 指标口径" subtitle="帮助理解患者流量与流程效率口径" tooltip-text="用于说明挂号、候诊和门转住院等指标的含义。" :items="definitionItems" />
        <ExportPanel class="span-4" file-prefix="患者流动态监测" chart-id="patient-registration-trend" :rows="data.table" :summary-lines="summaryLines" />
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
import { createCategoryAxis, createLineSeries, createValueAxis } from '../utils/chartOptions'
import { chartAxis, formatNumber, formatPercentAxis, formatPercentValue, toSeries } from '../utils/formatters'

const { data, error } = useModuleData('patient-flow')

const metricCards = computed(() => [
  { ...(data.value?.kpis?.[0] || {}), tooltip: '挂号总量是患者入口流量的核心指标。' },
  { ...(data.value?.kpis?.[1] || {}), tooltip: '复诊率用于观察患者黏性和随访需求。' },
  { ...(data.value?.kpis?.[2] || {}), tooltip: '排队时长反映患者进入就诊流程前的等待压力。' },
  { ...(data.value?.kpis?.[3] || {}), tooltip: '候诊时长反映医生接诊前的流程效率。' },
  { ...(data.value?.kpis?.[4] || {}), tooltip: '门转住院率体现门诊向住院的转化效率。' },
  { ...(data.value?.kpis?.[5] || {}), tooltip: '流量压力等级用于快速识别高峰风险。' }
])

const registrationOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.registrationTrend || [])),
  yAxis: createValueAxis(),
  series: [createLineSeries('挂号总量', toSeries(data.value?.registrationTrend || [], 'total_registration_count'), { areaStyle: { opacity: 0.08 } })]
}))

const revisitOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.revisitTrend || [])),
  yAxis: createValueAxis((value) => formatPercentAxis(value)),
  series: [createLineSeries('复诊率', (data.value?.revisitTrend || []).map((item) => item.revisit_rate))]
}))

const queueOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.queueTrend || [])),
  yAxis: createValueAxis((value) => `${value} 分`),
  series: [createLineSeries('排队时长', toSeries(data.value?.queueTrend || [], 'avg_queue_wait_minutes'))]
}))

const consultOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.consultTrend || [])),
  yAxis: createValueAxis((value) => `${value} 分`),
  series: [createLineSeries('候诊时长', toSeries(data.value?.consultTrend || [], 'avg_consult_wait_minutes'))]
}))

const conversionOption = computed(() => ({
  xAxis: createCategoryAxis(chartAxis(data.value?.conversionTrend || [])),
  yAxis: createValueAxis((value) => formatPercentAxis(value)),
  series: [createLineSeries('门转住院率', (data.value?.conversionTrend || []).map((item) => item.outpatient_to_inpatient_rate))]
}))

const definitionItems = computed(() => [
  { label: '挂号总量', text: '按月汇总挂号人次，用于观察前台流量。' },
  { label: '复诊率', text: '复诊人数 / 挂号总量，按月统计。' },
  { label: '排队 / 候诊时长', text: '单位为分钟，用于评估流程效率与患者等待体验。' },
  { label: '门转住院率', text: '门诊转住院人数 / 挂号总量，用于观察转化效率。' }
])

const summaryLines = computed(() => {
  const selected = data.value?.selected || {}
  return [
    '模块：患者流动态监测',
    `月份：${data.value?.selectedMonth || '-'}`,
    `挂号总量：${formatNumber(selected.total_registration_count, 0)} 人次`,
    `复诊率：${formatPercentValue(selected.revisit_rate)}`,
    `排队时长：${formatNumber(selected.avg_queue_wait_minutes)} 分钟`,
    `候诊时长：${formatNumber(selected.avg_consult_wait_minutes)} 分钟`,
    `门转住院率：${formatPercentValue(selected.outpatient_to_inpatient_rate)}`
  ]
})

const columns = [
  { key: 'stat_month', label: '月份' },
  { key: 'total_registration_count', label: '挂号总量' },
  { key: 'revisit_rate', label: '复诊率', percent: true },
  { key: 'avg_queue_wait_minutes', label: '排队时长' },
  { key: 'avg_consult_wait_minutes', label: '候诊时长' },
  { key: 'outpatient_to_inpatient_rate', label: '门转住院率', percent: true },
  { key: 'flow_pressure_level', label: '压力等级' },
  { key: 'wait_time_warning_flag', label: '等待预警' }
]
</script>
