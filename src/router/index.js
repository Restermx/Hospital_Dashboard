import { createRouter, createWebHistory } from 'vue-router'

import AppShell from '../layouts/AppShell.vue'

const HospitalOverviewView = () => import('../views/HospitalOverviewView.vue')
const DepartmentPerformanceView = () => import('../views/DepartmentPerformanceView.vue')
const PatientFlowView = () => import('../views/PatientFlowView.vue')
const QualityAlertView = () => import('../views/QualityAlertView.vue')
const InventoryView = () => import('../views/InventoryView.vue')
const FinanceView = () => import('../views/FinanceView.vue')
const GovernanceOverviewView = () => import('../views/GovernanceOverviewView.vue')

const routes = [
  {
    path: '/',
    component: AppShell,
    redirect: '/overview',
    children: [
      { path: 'overview', name: 'overview', component: HospitalOverviewView, meta: { title: '医院运营总览', subtitle: '聚焦门急诊、住院、收入与总览预警。' } },
      { path: 'department-performance', name: 'department-performance', component: DepartmentPerformanceView, meta: { title: '科室绩效分析', subtitle: '展示科室业务量、收入表现、绩效分层与风险状态。' } },
      { path: 'patient-flow', name: 'patient-flow', component: PatientFlowView, meta: { title: '患者流动态监测', subtitle: '关注挂号、复诊、等待时长与门转住院效率。' } },
      { path: 'quality-alert', name: 'quality-alert', component: QualityAlertView, meta: { title: '医疗质量指标预警', subtitle: '直接基于质量主题表识别住院质量风险。' } },
      { path: 'inventory', name: 'inventory', component: InventoryView, meta: { title: '物资库存管理', subtitle: '监控库存总额、周转效率与临期负库存风险。' } },
      { path: 'finance', name: 'finance', component: FinanceView, meta: { title: '财务收益分析', subtitle: '查看收入结构、费用水平与财务预警信号。' } },
      { path: 'governance-overview', name: 'governance-overview', component: GovernanceOverviewView, meta: { title: '数据治理与质量概览', subtitle: '聚合源表规模、脏数据分布、映射覆盖率与可分析质量。' } }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
