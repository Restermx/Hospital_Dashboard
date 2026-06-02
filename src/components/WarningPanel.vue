<template>
  <section class="panel warning-panel">
    <header class="chart-panel__header">
      <div class="info-panel__title">
        <h3>{{ title }}</h3>
        <InfoTooltip v-if="tooltipText" :text="tooltipText" />
      </div>
      <p v-if="subtitle">{{ subtitle }}</p>
    </header>
    <div class="warning-panel__list">
      <div v-for="item in items" :key="item.label" class="warning-panel__item">
        <div>
          <p class="warning-panel__label">{{ item.label }}</p>
          <strong class="warning-panel__value">{{ item.value }}</strong>
        </div>
        <StatusTag v-if="item.tone && item.tone !== 'neutral'" :label="item.value" :tone="item.tone" />
      </div>
    </div>
  </section>
</template>

<script setup>
import InfoTooltip from './InfoTooltip.vue'
import StatusTag from './StatusTag.vue'

defineProps({
  title: { type: String, required: true },
  subtitle: { type: String, default: '' },
  tooltipText: { type: String, default: '' },
  items: { type: Array, default: () => [] }
})
</script>
