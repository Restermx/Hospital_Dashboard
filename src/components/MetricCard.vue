<template>
  <article class="metric-card panel">
    <div class="metric-card__head">
      <span class="metric-card__dot" :class="`metric-card__dot--${tone}`"></span>
      <p class="metric-card__title">{{ displayTitle }}</p>
      <InfoTooltip v-if="tooltip" :text="tooltip" />
    </div>
    <p class="metric-card__value">
      {{ formattedValue }}
      <span v-if="unit" class="metric-card__unit">{{ unit }}</span>
    </p>
    <p v-if="changeText || helper" class="metric-card__meta">
      <span v-if="changeText" :class="changeClass">{{ changeText }}</span>
      <span v-if="helper">{{ helper }}</span>
    </p>
  </article>
</template>

<script setup>
import { computed } from 'vue'

import InfoTooltip from './InfoTooltip.vue'

const props = defineProps({
  title: { type: String, default: '' },
  label: { type: String, default: '' },
  value: { type: [Number, String], default: 0 },
  unit: { type: String, default: '' },
  tone: { type: String, default: 'blue' },
  change: { type: Number, default: null },
  isPercent: { type: Boolean, default: false },
  helper: { type: String, default: '' },
  tooltip: { type: String, default: '' }
})

const displayTitle = computed(() => props.title || props.label)

const formattedValue = computed(() => {
  if (typeof props.value === 'string') {
    return props.value
  }
  const value = Number(props.value || 0)
  if (props.isPercent) {
    return (value * 100).toLocaleString('zh-CN', { maximumFractionDigits: 2 })
  }
  return value.toLocaleString('zh-CN', { maximumFractionDigits: 2 })
})

const changeText = computed(() => {
  if (props.change === null || props.change === undefined || Number.isNaN(props.change)) {
    return ''
  }
  const percentage = Math.abs(props.change * 100).toFixed(1)
  const prefix = props.change >= 0 ? '+' : '-'
  return `较上月 ${prefix}${percentage}%`
})

const changeClass = computed(() => {
  if (props.change === null || props.change === undefined) {
    return ''
  }
  return props.change >= 0 ? 'metric-card__change metric-card__change--up' : 'metric-card__change metric-card__change--down'
})
</script>
