<template>
  <main class="m4-page m4-dashboard">
    <div class="m4-page-head">
      <div><h1>Learning dashboard</h1><p class="m4-muted">Choose a learner to see their activities, stars and saved settings.</p></div>
      <div class="m4-actions"><button class="m4-btn secondary" @click="load" :disabled="loading">Refresh</button><RouterLink class="m4-btn secondary" to="/login">← Back to classroom</RouterLink></div>
    </div>
    <p v-if="error" class="m4-error" role="alert">{{error}}</p><p v-if="loading" role="status">Loading dashboard…</p>
    <template v-if="data">
      <section class="m4-stats" aria-label="Class summary">
        <div class="m4-stat"><span>Learners</span><strong>{{data.summary.learner_count}}</strong></div>
        <div class="m4-stat"><span>Completed attempts</span><strong>{{data.summary.completed}}</strong></div>
        <div class="m4-stat"><span>Average score</span><strong>{{score(data.summary.average_score)}}</strong></div>
        <div class="m4-stat"><span>Learning time</span><strong>{{duration(data.summary.duration_seconds)}}</strong></div>
      </section>
      <div class="m4-dashboard-grid">
        <section class="m4-panel">
          <div class="m4-section-head">
            <h2>Learner progress</h2>
            <label class="m4-search"><span class="sr-only">Search learners</span><input v-model="query" placeholder="Search learners"/></label>
          </div>
          <div v-if="filtered.length" class="m4-scroll" role="region" aria-label="Learner progress table" tabindex="0">
            <table class="m4-table">
              <thead><tr><th scope="col">Learner</th><th scope="col">Completed</th><th scope="col">Avg. score</th><th scope="col">Time</th><th scope="col">Report</th></tr></thead>
              <tbody><tr v-for="{learner,summary} in filtered" :key="learner.id">
                <td class="who"><div class="m4-learner"><span aria-hidden="true" class="m4-avatar">
                  <Picture v-if="hasPortrait(learner.avatar_key)" :name="learner.avatar_key" />
                  <template v-else>{{ avatarIcon(learner.avatar_key) }}</template>
                </span><strong>{{learner.display_name}}</strong></div></td>
                <td data-label="Completed">{{summary.completed}}</td>
                <td data-label="Avg. score">{{score(summary.average_score)}}</td>
                <td data-label="Time">{{duration(summary.duration_seconds)}}</td>
                <td class="view-report"><RouterLink class="m4-btn secondary" :aria-label="`View report for ${learner.display_name}`" :to="{name:'member4-report',params:{learnerId:learner.id}}">View</RouterLink></td>
              </tr></tbody>
            </table>
          </div>
          <p v-else class="m4-empty">{{query ? "No matching learner." : "No learners assigned."}}</p>
        </section>
        <CategoryChart :categories="data.categories" title="Activity categories"/>
      </div>
    </template>
  </main>
</template>
<script setup lang="ts">
import Picture from "../../child/Picture.vue";
import { avatarIcon, hasPortrait } from "../../child/avatar";
import { computed,onMounted,ref } from "vue";
import { RouterLink } from "vue-router";
import { dashboardApi } from "../api/dashboardApi";
import type { Dashboard } from "../../progressPages/types";
import { duration,score } from "../../progressPages/format";
import CategoryChart from "../../progressPages/components/CategoryChart.vue";
import { describeApiError } from "../../loginPages/api/errors";
const data=ref<Dashboard|null>(null),loading=ref(false),error=ref(""),query=ref("");
const filtered=computed(() => data.value?.learners.filter(x=>x.learner.display_name.toLowerCase().includes(query.value.toLowerCase().trim())) ?? []);
async function load(){if(loading.value)return;loading.value=true;error.value="";try{data.value=await dashboardApi.overview();}catch(e){error.value=describeApiError(e,"Could not load dashboard.");}finally{loading.value=false;}}
onMounted(()=>void load());
</script>
