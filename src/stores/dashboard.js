import { defineStore } from 'pinia'

import { staticDataRequest } from '../utils/staticDataClient'

async function request(path, params = {}, context = {}) {
  return staticDataRequest(path, params, context)
}

export const useDashboardStore = defineStore('dashboard', {
  state: () => ({
    initialized: false,
    filters: {
      month: '',
      department: ''
    },
    dictionaries: {
      months: [],
      departments: []
    },
    refreshInfo: null,
    summary: null,
    loading: false,
    error: ''
  }),
  actions: {
    async initialize() {
      this.loading = true
      this.error = ''
      try {
        const [dictionaries, refreshInfo] = await Promise.all([
          request('/meta/filters'),
          request('/meta/refresh-info')
        ])
        this.dictionaries = dictionaries
        this.refreshInfo = refreshInfo
        this.filters.month = dictionaries.latestMonthByModule.hospital_overview || dictionaries.months.at(-1) || ''
        await this.loadSummary()
        this.initialized = true
      } catch (error) {
        this.error = error.message
      } finally {
        this.loading = false
      }
    },
    async loadSummary() {
      this.summary = await request('/summary', { month: this.filters.month })
    },
    async fetchModule(modulePath, extraParams = {}) {
      return request(`/modules/${modulePath}`, {
        month: this.filters.month,
        department: this.filters.department,
        ...extraParams
      }, {
        departmentKeys: this.dictionaries.departmentKeys
      })
    },
    updateFilters(nextFilters) {
      this.filters = {
        ...this.filters,
        ...nextFilters
      }
    },
    resetDepartment() {
      this.filters.department = ''
    }
  }
})
