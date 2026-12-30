<template>
  <main class="page-card">
    <h1>{{ store.role === 'teacher' ? 'Choose your picture' : 'My picture' }}</h1>

    <template v-if="store.role === 'teacher'">
      <p class="hint">
        Tap your picture to start.
      </p>

      <section class="info-panel" aria-live="polite">
        <p v-if="store.error" class="alert alert-error" role="alert">
          {{ store.error }}
        </p>

        <div v-if="store.learners.length" class="learner-grid">
          <button
            v-for="learner in store.learners"
            :key="learner.id"
            type="button"
            class="avatar-button"
            :disabled="store.loading"
            :aria-label="`Select ${learner.display_name}`"
            @click="chooseLearner(learner.id)"
          >
            <Picture v-if="hasPortrait(learner.avatar_key)" class="portrait" :name="learner.avatar_key" />
            <span v-else class="avatar-icon" aria-hidden="true">{{
              avatarIcon(learner.avatar_key)
            }}</span>
            <span class="avatar-name">{{ learner.display_name }}</span>
          </button>
        </div>
        <p v-else class="hint">
          {{
            store.loading
              ? "Loading learners..."
              : "No learners are assigned to this teacher."
          }}
        </p>

        <div class="actions-row" style="margin-top: 12px;">
          <RouterLink class="button button-secondary" to="/login">← Back to classroom</RouterLink>
          <RouterLink class="button button-secondary" to="/dashboard">Teacher dashboard</RouterLink>
        </div>

        <details><summary>Teacher tools</summary>
        <p>
          <strong>Signed in as:</strong> {{ teacherName }}
        </p>
        <p v-if="store.classroomSession">
          <strong>Classroom session:</strong> open
          <span v-if="store.classroomSession.opened_at">
            ({{ formatTime(store.classroomSession.opened_at) }})
          </span>
        </p>

        <div class="actions-row">
          <button
            type="button"
            class="button button-secondary"
            :disabled="store.loading"
            @click="closeSession"
          >
            Close classroom session
          </button>
          <button
            type="button"
            class="button button-secondary"
            :disabled="store.loading"
            @click="signOut"
          >
            Sign out
          </button>
        </div>
        </details>
      </section>
    </template>

    <template
      v-else-if="
        store.role === 'child' && store.activeLearner && store.preferences
      "
    >
      <section class="info-panel" aria-live="polite">
        <div class="learner-heading">
          <Picture v-if="hasPortrait(store.activeLearner.avatar_key)" class="portrait" :name="store.activeLearner.avatar_key" />
          <span v-else class="avatar-icon avatar-icon-large" aria-hidden="true">{{
            avatarIcon(store.activeLearner.avatar_key)
          }}</span>
          <h2>{{ store.activeLearner.display_name }}</h2>
        </div>

        <RouterLink class="button" to="/home">← Back</RouterLink>
        <p class="hint">Saved interaction preferences for this learner.</p>

        <dl class="preferences-list">
          <div>
            <dt>Font size</dt>
            <dd>{{ store.preferences.font_size }}</dd>
          </div>
          <div>
            <dt>High contrast</dt>
            <dd>{{ store.preferences.high_contrast ? "On" : "Off" }}</dd>
          </div>
          <div>
            <dt>Speech enabled</dt>
            <dd>{{ store.preferences.speech_enabled ? "On" : "Off" }}</dd>
          </div>
          <div>
            <dt>Speech rate</dt>
            <dd>{{ store.preferences.speech_rate }}</dd>
          </div>
        </dl>

        <p class="hint">
          Only this learner's profile and preferences are available. To choose a
          different learner, a teacher must sign in again.
        </p>

        <div class="actions-row">
          <button
            type="button"
            class="button button-secondary"
            @click="teacherSignIn"
          >
            Teacher sign in
          </button>
        </div>
      </section>
    </template>

    <section v-else class="info-panel">
      <p class="hint">
        An active classroom session is required. Redirecting to teacher sign-in...
      </p>
    </section>
  </main>
</template>

<script setup lang="ts">
/**
 * Avatar selection and learner profile entry.
 *
 * Teacher mode: lists only learners assigned to the signed-in teacher and
 * offers avatar selection. Child mode: shows only the selected learner's
 * profile and saved preferences. The router guard verifies the server session
 * before entering; the backend also checks every request.
 */
import { computed, onMounted } from "vue";
import Picture from "../../child/Picture.vue";
import { avatarIcon, hasPortrait } from "../../child/avatar";
import { useRouter } from "vue-router";

import { useLoginStore } from "../stores/login";

const router = useRouter();
const store = useLoginStore();

const teacherName = computed(() => {
  const teacher = store.teacher;
  if (!teacher) {
    return "";
  }
  const fullName = `${teacher.first_name} ${teacher.last_name}`.trim();
  return fullName || teacher.username;
});

function formatTime(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString();
}

onMounted(async () => {
  // Defense in depth: the router guard has already checked the backend, but
  // never render learner data without a valid session in the store.
  if (store.role === "teacher" && store.hasActiveClassroomSession) {
    await store.fetchLearners();
    return;
  }

  if (
    store.role === "child" &&
    store.hasActiveClassroomSession &&
    store.activeLearner &&
    store.preferences
  ) {
    return;
  }

  await router.replace({
    name: "teacher-login",
    query: { reason: "classroom_session_required" },
  });
});

async function chooseLearner(learnerId: number): Promise<void> {
  if (await store.selectLearner(learnerId)) await router.replace("/home");
}

async function closeSession(): Promise<void> {
  const closed = await store.closeClassroomSession();
  if (closed) {
    await router.replace({ name: "teacher-login" });
  }
}

async function signOut(): Promise<void> {
  await store.logout();
  await router.replace({ name: "teacher-login" });
}

async function teacherSignIn(): Promise<void> {
  // Remove the child token and return to the form; the backend classroom
  // session remains active for the next teacher sign-in.
  store.clearSession();
  await router.replace({ name: "teacher-login" });
}
</script>

<style scoped>
.portrait { width:min(100%,112px) }
.learner-heading .portrait { width:110px }
summary { cursor:pointer; padding:12px 0; min-height:48px; text-align:center; font-weight:800 }
summary:focus-visible { outline:3px solid #115c46 }
.welcome .avatar-button { align-items:center; justify-content:center; min-height:135px; border:2px solid #648377 }
.welcome .avatar-button:focus-visible { outline-color:#0b4839 }
</style>
