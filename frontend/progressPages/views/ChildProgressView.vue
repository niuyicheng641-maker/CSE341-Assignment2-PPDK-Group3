<template>
  <main class="m4-page">
    <div class="m4-page-head"><div><p class="m4-eyebrow">My learning</p><h1>My progress</h1></div><RouterLink class="m4-btn secondary" to="/avatars">Back</RouterLink></div>
    <SyncStatus />
    <p v-if="error" role="alert" class="m4-error">{{error}}</p>
    <p v-if="loading" role="status">Loading progress…</p>
    <template v-if="report">
      <div class="m4-stats three">
        <div class="m4-stat"><span>Completed</span><strong>{{report.summary.completed}}</strong></div>
        <div class="m4-stat"><span>Average score</span><strong>{{score(report.summary.average_score)}}</strong></div>
        <div class="m4-stat"><span>Learning time</span><strong>{{duration(report.summary.duration_seconds)}}</strong></div>
      </div>
      <CategoryChart :categories="report.categories" title="My activities"/>
      <section class="m4-panel"><div class="m4-section-head"><h2>Recent results</h2><button class="m4-btn secondary" @click="load(offset)" :disabled="loading || !online">Refresh</button></div>
        <ResultTable :records="report.records"/>
        <div class="m4-pagination"><button class="m4-btn secondary" :disabled="offset === 0 || loading || !online" @click="load(Math.max(0,offset-20))">Previous</button><span>{{report.summary.completed ? offset+1 : 0}}–{{offset+report.records.length}} of {{report.summary.completed}}</span><button class="m4-btn secondary" :disabled="offset+20 >= report.summary.completed || loading || !online" @click="load(offset+20)">Next</button></div>
      </section>
    </template>
  </main>
</template>
<script setup lang="ts">
import { onMounted, ref, watch } from "vue";
import { RouterLink } from "vue-router";
import { ownProgress } from "../api/progressApi";
import type { LearnerReport } from "../types";
import { duration, score } from "../format";
import { useProgressSync } from "../offline/sync";
import SyncStatus from "../components/SyncStatus.vue";
import CategoryChart from "../components/CategoryChart.vue";
import ResultTable from "../components/ResultTable.vue";
import { describeApiError } from "../../loginPages/api/errors";

const report = ref<LearnerReport|null>(null), loading = ref(false), error = ref(""), offset = ref(0);
const {online,lastSynchronized} = useProgressSync();
async function load(next=0) {
  if (loading.value || !online.value) return;
  loading.value=true; error.value="";
  try { report.value=await ownProgress(next); offset.value=next; }
  catch(e) {error.value=describeApiError(e,"Could not load progress.");}
  finally {loading.value=false;}
}
onMounted(() => void load());
watch(lastSynchronized, () => { if (online.value) void load(0); });
</script>
