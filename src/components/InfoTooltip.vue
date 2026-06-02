<template>
  <span class="info-tooltip" tabindex="0">
    <span class="info-tooltip__trigger">?</span>
    <span class="info-tooltip__content">{{ text }}</span>
  </span>
</template>

<script setup>
defineProps({
  text: { type: String, required: true }
})
</script>
