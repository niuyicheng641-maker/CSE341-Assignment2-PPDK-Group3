<template>
  <div v-if="records.length" class="m4-scroll" role="region" aria-label="Activity records table" tabindex="0">
    <table class="m4-table records">
      <thead><tr>
        <th scope="col">Activity</th><th scope="col">Category</th><th scope="col">Score</th>
        <th scope="col">Stars</th><th scope="col">Time</th><th scope="col">Completed</th>
      </tr></thead>
      <tbody>
        <tr v-for="r in records" :key="r.completion_id">
          <td class="record-name"><strong>{{ r.activity_title || practiceName(r.activity_id) }}</strong>
            <small v-if="r.activity_title">{{ r.activity_id }}</small></td>
          <td data-label="Category">{{ label(r.category) }}</td>
          <td data-label="Score">{{ r.score }}%</td>
          <td data-label="Stars">{{ r.stars ?? "—" }}</td>
          <td data-label="Time">{{ duration(r.duration_seconds) }}</td>
          <td data-label="Completed"><time :datetime="r.completed_at">{{ new Date(r.completed_at).toLocaleString() }}</time></td>
        </tr>
      </tbody>
    </table>
  </div>
  <p v-else class="m4-empty">No completed activities yet.</p>
</template>
<script setup lang="ts">
import { CATEGORIES, type Category, type ProgressRecord } from "../types";
import { duration } from "../format";
defineProps<{ records: ProgressRecord[] }>();
function label(key: Category) { return CATEGORIES.find(c => c.key === key)?.label ?? key; }
function practiceName(id: string) {
  if (id === "member4-practice-counting") return "Count the dots";
  return id === "member4-demo-math" ? "Practice demo" : id;
}
</script>
