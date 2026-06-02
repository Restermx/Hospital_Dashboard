import { ref, watch } from 'vue'

import { useDashboardStore } from '../stores/dashboard'

export function useModuleData(moduleName, extraParams = () => ({})) {
  const store = useDashboardStore()
  const loading = ref(false)
  const error = ref('')
  const data = ref(null)

  async function load() {
    loading.value = true
    error.value = ''
    try {
      data.value = await store.fetchModule(moduleName, extraParams())
    } catch (loadError) {
      error.value = loadError.message
    } finally {
      loading.value = false
    }
  }

  watch(
    () => [store.filters.month, store.filters.department],
    () => {
      load()
    },
    { immediate: true }
  )

  return { loading, error, data, reload: load }
}
