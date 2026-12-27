<template>
  <main class="m4-page m4-demo">
    <div class="m4-page-head">
      <div><p class="m4-eyebrow">Integration test</p><h1>Offline progress demo</h1><p class="m4-muted">This sample result tests Member 4's actual storage and sync. It is not Member 1's learning exercise.</p></div>
      <RouterLink class="m4-btn secondary" to="/avatars">Back</RouterLink>
    </div>
    <SyncStatus/>
    <section class="m4-panel">
      <h2>Record a sample mathematics result</h2>
      <p>Start while connected, then disconnect via browser DevTools or device Wi-Fi. Save the preloaded sample result and reconnect.</p>
      <div class="m4-sample">
        <span>Activity</span><strong>Member 4 demo · Mathematics</strong>
        <span>Score</span><strong>80%</strong>
        <span>Learning time</span><strong>2 minutes</strong>
      </div>
      <p v-if="message" role="status" class="m4-success">{{message}}</p>
      <p v-if="error" role="alert" class="m4-error">{{error}}</p>
      <div class="m4-actions">
        <button class="m4-btn" :disabled="saving || saved || !scope" @click="save">{{ saving ? "Saving…" : saved ? "Saved locally" : "Save sample result" }}</button>
        <button class="m4-btn secondary" :disabled="saving" @click="newAttempt">New sample attempt</button>
        <RouterLink class="m4-btn secondary" to="/progress/me">My progress</RouterLink>
      </div>
      <small class="m4-muted">Each new attempt has a unique completion ID. Replaying the same ID cannot create an extra record.</small>
    </section>
    <section class="m4-panel">
      <h2>Test sequence</h2>
      <ol class="m4-steps"><li>Open this screen online as a selected learner.</li><li>Switch the browser network to offline without refreshing.</li><li>Save the sample result; Pending should increase.</li><li>Restore the network and wait for Pending to reach zero.</li><li>Sign in as the teacher again and check the learner report.</li></ol>
    </section>
  </main>
</template>
<script setup lang="ts">
import { ref } from "vue";
import { RouterLink } from "vue-router";
import SyncStatus from "../components/SyncStatus.vue";
import { getProgressScope, newCompletionId, submitActivityCompletion } from "../offline/sync";
const scope = getProgressScope();
const id = ref(newCompletionId()), saved = ref(false), saving = ref(false), message=ref(""), error=ref("");
let completedAt: string | null = null;
function newAttempt() {id.value=newCompletionId(); completedAt=null; saved.value=false; message.value=""; error.value="";}
async function save() {
  if (!scope || saving.value || saved.value) return;
  saving.value=true; error.value=""; completedAt ||= new Date().toISOString();
  try {
    await submitActivityCompletion({completion_id:id.value, activity_id:"member4-demo-math", category:"mathematics", score:80, duration_seconds:120, completed_at:completedAt},scope);
    saved.value=true; message.value="Saved to local storage. The sync status above shows delivery.";
  } catch(e) {error.value=e instanceof Error ? e.message : "Could not save. Retry before leaving.";}
  finally {saving.value=false;}
}
</script>
