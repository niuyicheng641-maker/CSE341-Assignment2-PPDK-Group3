<template>
  <section class="m4-panel m4-no-print">
    <h2>Interaction preferences</h2>
    <p class="m4-muted">Font size and high contrast apply when the learner selects their avatar. Learner text uses a minimum base size of 16 px.</p>
    <p v-if="error" class="m4-error" role="alert">{{error}}</p>
    <p v-if="loading" role="status">Loading preferences…</p>
    <form v-if="form" @submit.prevent="save" class="m4-pref-form">
      <label>Font size <input type="number" v-model.number="form.font_size" min="12" max="32" required/></label>
      <label>Speech rate <input type="number" v-model.number="form.speech_rate" min="1" max="10" required/></label>
      <label class="m4-check"><input type="checkbox" v-model="form.high_contrast"/> High contrast</label>
      <label class="m4-check"><input type="checkbox" v-model="form.speech_enabled"/> Speech enabled</label>
      <div><button class="m4-btn" :disabled="saving">{{saving?'Saving…':'Save preferences'}}</button></div>
      <p v-if="message" class="m4-success" role="status">{{message}}</p>
    </form>
  </section>
</template>
<script setup lang="ts">
import { onMounted,ref } from "vue";
import { learnerApi } from "../api/dashboardApi";
import type { LearnerPreferences } from "../../loginPages";
import { describeApiError } from "../../loginPages/api/errors";
const props=defineProps<{learnerId:number}>();
const form=ref<LearnerPreferences|null>(null),loading=ref(false),saving=ref(false),error=ref(""),message=ref("");
onMounted(async()=>{loading.value=true;try{form.value=(await learnerApi.getPreferences(props.learnerId)).preferences;}catch(e){error.value=describeApiError(e,"Could not load preferences.");}finally{loading.value=false;}});
async function save(){if(!form.value)return;saving.value=true;error.value="";message.value="";try{form.value=(await learnerApi.updatePreferences(props.learnerId,{...form.value})).preferences;message.value="Preferences saved.";}catch(e){error.value=describeApiError(e,"Could not save preferences.");}finally{saving.value=false;}}
</script>
