<template>
  <div class="shell">
    <aside class="sidebar">
      <div class="brand">
        <p class="brand__eyebrow">Hospital Dashboard</p>
        <h1>医院运营决策支持平台</h1>
        <p class="brand__desc">统一查看运营、绩效、患者流、质量、库存、财务与治理表现。</p>
      </div>

      <nav class="nav">
        <RouterLink
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          class="nav__link"
        >
          <span class="nav__icon">
            <img class="nav__icon-image" :src="item.icon" :alt="item.label" />
          </span>
          <span class="nav__body">
            <span class="nav__title">{{ item.label }}</span>
            <span class="nav__meta">{{ item.meta }}</span>
          </span>
        </RouterLink>
      </nav>
    </aside>

    <div class="main">
      <header class="topbar">
        <div class="topbar__title">
          <p class="section-tag">数据总览</p>
          <h2>{{ route.meta.title || '医院运营总览' }}</h2>
          <p class="topbar__subtitle">{{ route.meta.subtitle || '' }}</p>
        </div>

        <div class="topbar__aside">
          <div class="topbar__badge">
            <span class="status-dot"></span>
            <span>{{ store.refreshInfo?.latestMonth || '未获取月份' }}</span>
          </div>
        </div>
      </header>

      <GlobalFilterBar />

      <section v-if="store.error" class="panel panel--danger">
        <strong>加载失败：</strong>{{ store.error }}
      </section>

      <main class="content">
        <RouterView v-slot="{ Component, route: viewRoute }">
          <Transition name="view-fade" mode="out-in">
            <component :is="Component" :key="viewRoute.fullPath" />
          </Transition>
        </RouterView>
      </main>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRoute } from 'vue-router'

import overviewIcon from '../assets/icons/overview.svg'
import departmentIcon from '../assets/icons/department.svg'
import patientIcon from '../assets/icons/patient.svg'
import qualityIcon from '../assets/icons/quality.svg'
import inventoryIcon from '../assets/icons/inventory.svg'
import financeIcon from '../assets/icons/finance.svg'
import governanceIcon from '../assets/icons/governance.svg'
import GlobalFilterBar from '../components/GlobalFilterBar.vue'
import { useDashboardStore } from '../stores/dashboard'

const store = useDashboardStore()
const route = useRoute()

const navItems = [
  { to: '/overview', icon: overviewIcon, label: '医院运营总览', meta: '门急诊、住院、收入、预警' },
  { to: '/department-performance', icon: departmentIcon, label: '科室绩效分析', meta: '收入、业务量、绩效、风险' },
  { to: '/patient-flow', icon: patientIcon, label: '患者流动态监测', meta: '挂号、复诊、等待、转住院' },
  { to: '/quality-alert', icon: qualityIcon, label: '医疗质量指标预警', meta: '院感、ICU、再手术、再入院' },
  { to: '/inventory', icon: inventoryIcon, label: '物资库存管理', meta: '库存、周转、预警、消耗' },
  { to: '/finance', icon: financeIcon, label: '财务收益分析', meta: '收入、结构、费用、风险' },
  { to: '/governance-overview', icon: governanceIcon, label: '数据治理与质量概览', meta: '源表、清洗、映射、质量' }
]

onMounted(async () => {
  if (!store.initialized) {
    await store.initialize()
  }
})
</script>
