const chartRegistry = new Map()

export function registerChart(id, instance) {
  if (!id || !instance) {
    return
  }
  chartRegistry.set(id, instance)
}

export function unregisterChart(id) {
  if (!id) {
    return
  }
  chartRegistry.delete(id)
}

export function getChart(id) {
  return chartRegistry.get(id)
}
