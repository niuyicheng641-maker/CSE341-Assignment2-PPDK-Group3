<template>
  <section class="m4-panel">
    <h2>{{ title }}</h2>
    <div v-for="item in categories" :key="item.category" class="m4-bar-row">
      <span>{{ item.label }}</span>
      <div class="m4-bar-track" aria-hidden="true"><div class="m4-bar-fill" :style="{width: (item.completed / max * 100) + '%'}"></div></div>
      <strong>{{ item.completed }}</strong>
    </div>
    <p class="m4-muted">Number of completed attempts by category.</p>
  </section>
</template>
<script setup lang="ts">
import { computed } from "vue";
import type { CategorySummary } from "../types";
const props = defineProps<{categories: CategorySummary[]; title: string}>();
const max = computed(() => Math.max(1, ...props.categories.map(x => x.completed)));
</script>
