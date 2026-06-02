<template>
  <section class="panel info-panel">
    <header class="chart-panel__header">
      <div class="info-panel__title">
        <h3>{{ title }}</h3>
        <InfoTooltip v-if="tooltipText" :text="tooltipText" />
      </div>
      <p v-if="subtitle">{{ subtitle }}</p>
    </header>

    <div class="info-panel__list">
      <article v-for="item in items" :key="item.label" class="info-panel__item">
        <p class="info-panel__label">{{ item.label }}</p>
        <strong v-if="item.value" class="info-panel__value">{{ item.value }}</strong>
        <p v-if="item.text" class="info-panel__text">{{ item.text }}</p>
      </article>
    </div>
  </section>
</template>

<script setup>
import InfoTooltip from './InfoTooltip.vue'

defineProps({
  title: { type: String, required: true },
  subtitle: { type: String, default: '' },
  tooltipText: { type: String, default: '' },
  items: { type: Array, default: () => [] }
})
</script>
