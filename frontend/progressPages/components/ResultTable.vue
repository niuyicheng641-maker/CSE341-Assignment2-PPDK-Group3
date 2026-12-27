<template>
  <div v-if="records.length" class="m4-scroll" role="region" aria-label="Activity records table" tabindex="0">
    <table class="m4-table">
      <thead><tr><th scope="col">Activity</th><th scope="col">Category</th><th scope="col">Score</th><th scope="col">Time</th><th scope="col">Completed</th></tr></thead>
      <tbody><tr v-for="r in records" :key="r.completion_id"><td>{{r.activity_id === 'member4-practice-counting' ? 'Count the dots' : r.activity_id}}</td><td>{{label(r.category)}}</td><td>{{r.score}}%</td><td>{{duration(r.duration_seconds)}}</td><td>{{new Date(r.completed_at).toLocaleString()}}</td></tr></tbody>
    </table>
  </div>
  <p v-else class="m4-empty">No completed activities yet.</p>
</template>
<script setup lang="ts">
import type { ProgressRecord } from "../types";
import { CATEGORIES } from "../types";
import { duration } from "../format";
defineProps<{records: ProgressRecord[]}>();
function label(key: string) {return CATEGORIES.find(c => c.key === key)?.label ?? key;}
</script>
