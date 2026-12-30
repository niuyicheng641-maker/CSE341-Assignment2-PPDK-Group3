<script setup lang="ts">
defineProps<{ name: string }>();
</script>
<template>
  <svg viewBox="0 0 48 48" width="36" height="36" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <g v-if="name === 'Home'"><path d="M4 22 24 5l20 17M9 19v21h10V28h10v12h10V19"/></g>
    <g v-else-if="name === 'Talk'"><path d="M15 7h18q10 0 10 10v9q0 10-10 10H20L9 43v-9Q5 32 5 26v-9Q5 7 15 7Z"/><path stroke-width="5" d="M15 21h.1m9 0h.1m9 0h.1"/></g>
    <g v-else-if="name === 'Break'"><path d="M10 35C1 13 23 13 40 5c3 26-6 39-26 32M6 43l23-23M19 30l-1-8m1 8 9 1"/></g>
    <g v-else><path d="M5 18h8L24 8v32L13 30H5Z"/><path v-if="name === 'Muted'" d="m32 18 12 12m0-12L32 30"/><path v-else d="M31 17q7 7 0 14m6-20q13 13 0 26"/></g>
  </svg>
</template>
