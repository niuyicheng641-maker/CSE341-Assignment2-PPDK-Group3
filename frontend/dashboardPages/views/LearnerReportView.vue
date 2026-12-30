<template>
  <main class="m4-page m4-report">
    <div class="m4-page-head"><div><p class="m4-eyebrow">Learner report</p><h1>{{report?.learner.display_name ?? 'Learning report'}}</h1></div>
      <div class="m4-actions m4-no-print"><RouterLink class="m4-btn secondary" to="/dashboard">Back to dashboard</RouterLink><button class="m4-btn secondary" :disabled="!report || loading || exporting" @click="printReport">Print / PDF</button><button class="m4-btn" :disabled="!report || exporting || loading" @click="exportReport">{{exporting?'Exporting…':'Export CSV'}}</button></div>
    </div>
    <p v-if="error" class="m4-error" role="alert">{{error}}</p><p v-if="loading" role="status">Loading report…</p>
    <template v-if="report">
      <section class="m4-stats">
        <div class="m4-stat"><span>Completed attempts</span><strong>{{report.summary.completed}}</strong></div>
        <div class="m4-stat"><span>Average score</span><strong>{{score(report.summary.average_score)}}</strong></div>
        <div class="m4-stat"><span>Learning time</span><strong>{{duration(report.summary.duration_seconds)}}</strong></div>
        <div class="m4-stat"><span>Garden stars</span><strong>{{report.rewards?.available ? report.rewards.total_points : "—"}}</strong><small v-if="!report.rewards?.available">No star data available</small></div>
      </section>
      <div class="m4-report-grid">
        <CategoryChart :categories="report.categories" title="Learning categories"/>
        <section class="m4-panel earned" v-if="report.rewards?.available">
          <div class="m4-section-head">
            <h2>Garden badges</h2>
            <span>{{ report.rewards.achievements.length }} earned</span>
          </div>
          <p v-if="!report.rewards.achievements.length" class="m4-muted">Complete a Play &amp; learn activity to earn a badge.</p>
          <ul v-else>
            <li v-for="name in report.rewards.achievements" :key="name">
              <Picture :name="badgePicture(name)" /><span>{{ name }}</span>
            </li>
          </ul>
          <p class="m4-muted badge-note">Each activity earns one badge across all levels. Count the dots records practice only.</p>
        </section>
      </div>
      <section class="m4-panel">
        <h2>Activity records</h2><p class="m4-muted">Showing {{report.summary.completed ? offset+1 : 0}}–{{offset+report.records.length}} of {{report.summary.completed}} attempts.<span class="m4-no-print"> CSV includes all records. Print includes this page.</span></p>
        <ResultTable :records="report.records"/>
        <div class="m4-pagination m4-no-print"><button class="m4-btn secondary" :disabled="offset===0 || loading" @click="load(Math.max(0,offset-20))">Previous</button><button class="m4-btn secondary" :disabled="offset+20>=report.summary.completed || loading" @click="load(offset+20)">Next</button></div>
      </section>
      <PreferenceEditor :key="learnerId" :learner-id="learnerId"/>
    </template>
  </main>
</template>
<script setup lang="ts">
import Picture from "../../child/Picture.vue";
import { badgePicture } from "../../garden/collection";
import { computed,ref,watch } from "vue";
import { RouterLink,useRoute } from "vue-router";
import { dashboardApi } from "../api/dashboardApi";
import type { LearnerReport,ProgressRecord } from "../../progressPages/types";
import { duration,score } from "../../progressPages/format";
import CategoryChart from "../../progressPages/components/CategoryChart.vue";
import ResultTable from "../../progressPages/components/ResultTable.vue";
import PreferenceEditor from "../components/PreferenceEditor.vue";
import { downloadCsv } from "../exportCsv";
import { describeApiError } from "../../loginPages/api/errors";
const route=useRoute();
const learnerId=computed(()=>Number(route.params.learnerId));
const report=ref<LearnerReport|null>(null),offset=ref(0),loading=ref(false),error=ref(""),exporting=ref(false);
let generation=0;
async function load(next=0){const request=++generation,id=learnerId.value;loading.value=true;error.value="";
  try{const result=await dashboardApi.report(id,next);if(request===generation){report.value=result;offset.value=next;}}
  catch(e){if(request===generation)error.value=describeApiError(e,"Could not load report.");}
  finally{if(request===generation)loading.value=false;}
}
watch(learnerId,()=>{report.value=null;void load(0);},{immediate:true});
function printReport(){window.print();}
async function exportReport(){
  if(!report.value || exporting.value)return;exporting.value=true;error.value="";
  const id=learnerId.value;
  try{
    const first=await dashboardApi.report(id,0,100);
    const records:ProgressRecord[]=[...first.records];
    let next=100;
    while(next<first.summary.completed){
      const page=await dashboardApi.report(id,next,100);
      if(!page.records.length)break;records.push(...page.records);next+=100;
    }
    if(id!==learnerId.value)throw new Error("Selected learner changed.");
    // Concurrent updates can shift offset pages; detect duplicate/missing IDs
    // rather than silently returning an inconsistent report.
    if(new Set(records.map(r=>r.completion_id)).size!==records.length || records.length!==first.summary.completed)
      throw new Error("Records changed during export. Please retry.");
    downloadCsv(first,records);
  }catch(e){error.value=describeApiError(e,"Export failed. Please retry.");}
  finally{exporting.value=false;}
}
</script>
