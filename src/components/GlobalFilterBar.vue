<template>
  <section class="filter-bar panel">
    <div class="filter-bar__left">
      <div class="filter-group">
        <label>统计月份</label>
        <select :value="store.filters.month" @change="handleMonthChange">
          <option v-for="month in store.dictionaries.months" :key="month" :value="month">
            {{ month }}
          </option>
        </select>
      </div>

      <div v-if="showDepartmentFilter" class="filter-group">
        <label>科室筛选</label>
        <select :value="store.filters.department" @change="handleDepartmentChange">
          <option value="">全部科室</option>
          <option v-for="department in store.dictionaries.departments" :key="department" :value="department">
            {{ department }}
          </option>
        </select>
      </div>
    </div>

    <div class="filter-bar__right">
      <div class="filter-summary">
        <span class="filter-pill">最近刷新 {{ store.refreshInfo?.profile?.load_time || '未获取' }}</span>
        <span v-if="showDepartmentFilter && store.filters.department" class="filter-pill filter-pill--active">
          当前科室 {{ store.filters.department }}
        </span>
      </div>
      <button v-if="showDepartmentFilter && store.filters.department" class="filter-button" @click="resetDepartment">
        清空科室
      </button>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

import { useDashboardStore } from '../stores/dashboard'

const route = useRoute()
const store = useDashboardStore()

const showDepartmentFilter = computed(() => route.name === 'department-performance')

async function handleMonthChange(event) {
  store.updateFilters({ month: event.target.value })
  await store.loadSummary()
}

function handleDepartmentChange(event) {
  store.updateFilters({ department: event.target.value })
}

function resetDepartment() {
  store.resetDepartment()
}
</script>
