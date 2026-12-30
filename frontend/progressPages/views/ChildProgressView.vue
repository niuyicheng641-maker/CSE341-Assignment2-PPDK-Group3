<template>
  <main class="m4-page">
    <div class="m4-page-head"><div><p class="m4-eyebrow">My learning</p><h1>My progress</h1></div><RouterLink class="m4-btn secondary" to="/home">Back</RouterLink></div>
    <SyncStatus v-if="!online || pending || blocked" />
    <p v-if="error" role="alert" class="m4-error">{{error}}</p>
    <p v-if="loading" role="status">Loading progress…</p>
    <template v-if="report">
      <section class="milestone">
        <Picture :name="report.summary.completed ? 'trophy' : 'flower'" />
        <div>
          <h2 v-if="report.summary.completed">
            {{ report.summary.completed }} {{ report.summary.completed === 1 ? 'activity' : 'activities' }} finished!
          </h2>
          <h2 v-else>Ready to start?</h2>
          <p v-if="report.rewards?.available && report.rewards.total_points" class="star-total">
            <span aria-hidden="true">★</span> {{ report.rewards.total_points }}
            {{ report.rewards.total_points === 1 ? "star" : "stars" }} earned
          </p>
          <RouterLink class="m4-btn" to="/activities">Play &amp; learn</RouterLink>
        </div>
      </section>
      <section v-if="report.rewards?.achievements.length" class="awards" aria-labelledby="badges">
        <h2 id="badges">My badges</h2>
        <ul>
          <li v-for="name in report.rewards.achievements" :key="name">
            <Picture :name="badgePicture(name)" /><strong>{{ name }}</strong>
          </li>
        </ul>
      </section>
      <section v-if="finished.length" aria-labelledby="practised">
        <h2 id="practised">I practised</h2>
        <ul class="practised">
          <li v-for="item in finished" :key="item.category">
            <Picture :name="art[item.category]" />
            <strong>{{ item.label }}</strong>
            <span>{{ item.completed }} {{ item.completed === 1 ? 'time' : 'times' }}</span>
          </li>
        </ul>
      </section>
      <details>
        <summary>View detailed results</summary>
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
      </details>
    </template>
  </main>
</template>
<script setup lang="ts">
import { badgePicture } from "../../garden/collection";
import Picture from "../../child/Picture.vue";
import { computed, onMounted, ref, watch } from "vue";
import { RouterLink } from "vue-router";
import { ownProgress } from "../api/progressApi";
import type { Category, LearnerReport } from "../types";
import { duration, score } from "../format";
import { useProgressSync } from "../offline/sync";
import SyncStatus from "../components/SyncStatus.vue";
import CategoryChart from "../components/CategoryChart.vue";
import ResultTable from "../components/ResultTable.vue";
import { describeApiError } from "../../loginPages/api/errors";

const report = ref<LearnerReport|null>(null), loading = ref(false), error = ref(""), offset = ref(0);
const art: Record<Category, string> = {
  literacy: "book", mathematics: "count", cognitive: "shapes",
  communication: "speak", daily_living: "wash", social: "friends",
};
const finished = computed(() => report.value?.categories.filter(c => c.completed > 0) ?? []);
const {online,pending,blocked,lastSynchronized} = useProgressSync();
async function load(next=0) {
  if (loading.value || !online.value) return;
  loading.value=true; error.value="";
  try { report.value=await ownProgress(next); offset.value=next; }
  catch(e) {error.value=describeApiError(e,"Could not load progress.");}
  finally {loading.value=false;}
}
onMounted(() => void load());
watch(online, active => { if (active) void load(0); });
watch(lastSynchronized, () => { if (online.value) void load(0); });
</script>

<style scoped>
.m4-page { max-width:1000px; margin:auto; font-family:Nunito,sans-serif; min-width:0; grid-template-columns:minmax(0,1fr) }
.milestone, .practised li, .awards li { border:2px solid var(--border); border-radius:1.2em; display:flex; align-items:center; gap:1em; padding:1em; background:var(--surface) }
.milestone { background:var(--tint); gap:1.5em }
.milestone .picture { width:min(24vw,160px) }
.milestone h2 { font:800 1.6em/1.1 Baloo,Nunito,sans-serif }
.practised { display:grid; gap:.7em; grid-template-columns:repeat(auto-fit,minmax(min(100%,18em),1fr)); list-style:none; padding:0; margin:0 }
.practised li { padding:.6em; flex-wrap:wrap; gap:.6em }
.practised .picture { width:3.5em }
.practised li span:last-child { margin-left:auto; color:var(--muted) }
summary { cursor:pointer; padding:.7em 0; font-weight:800; min-height:48px }
details > * { margin-bottom:1em }
@media(max-width:520px) { .milestone { flex-direction:column; text-align:center; gap:.6em } .milestone h2 { font-size:1.25em } }
.star-total { font-size:1.2em; font-weight:850 }
.star-total span { color:#9b5500; font-size:1.25em }
.high-contrast .star-total span { color:var(--accent) }
.awards ul { list-style:none; padding:0; margin:0; display:flex; flex-wrap:wrap; gap:.7em }
.awards li { background:#fff5d3; border-color:#edcf78; padding:.4em 1em .4em .5em; border-radius:1em }
.high-contrast .awards li { background:var(--tint); border-color:var(--border) }
.awards .picture { width:3em }
</style>
