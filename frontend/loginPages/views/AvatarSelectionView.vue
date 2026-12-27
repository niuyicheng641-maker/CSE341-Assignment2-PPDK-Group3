<template>
  <main class="page-card">
    <template v-if="store.role === 'teacher'">
      <h1>Choose your avatar</h1>

      <section class="info-panel">
        <p>
          <strong>Signed in as:</strong> {{ teacherName }}
        </p>
        <p v-if="store.classroomSession">
          <strong>Classroom session:</strong> open
          <span v-if="store.classroomSession.opened_at">
            ({{ formatTime(store.classroomSession.opened_at) }})
          </span>
        </p>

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
            <span class="avatar-icon" aria-hidden="true">{{
              avatarIcon(learner.avatar_key)
            }}</span>
            <span class="avatar-name">{{ learner.display_name }}</span>
          </button>
        </div>
        <p v-else class="hint" role="status">
          {{
            store.loading
              ? "Loading learners..."
              : "No learners are assigned to this teacher."
          }}
        </p>

        <div class="actions-row">
          <RouterLink class="button button-secondary" to="/dashboard">Teacher dashboard</RouterLink>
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
      </section>
    </template>

    <template
      v-else-if="
        store.role === 'child' && store.activeLearner && store.preferences
      "
    >
      <div class="learner-heading">
        <span class="avatar-icon" aria-hidden="true">{{
          avatarIcon(store.activeLearner.avatar_key)
        }}</span>
        <h1 ref="learnerHeading" tabindex="-1">Hello, {{ store.activeLearner.display_name }}</h1>
      </div>

      <section aria-label="Learning">
        <h2>Practice and progress</h2>
        <div class="actions-row">
          <RouterLink class="button" to="/activities/counting">Count the dots</RouterLink>
          <RouterLink class="button button-secondary" to="/progress/me">My progress</RouterLink>
        </div>
      </section>

      <details class="learner-tools">
        <summary>Display preferences and testing</summary>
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

        <RouterLink class="button button-secondary" to="/progress/demo">Offline progress demo</RouterLink>
      </details>
      <div class="actions-row">
        <button type="button" class="button button-secondary" @click="teacherSignIn">
          Teacher sign in
        </button>
      </div>
    </template>

    <section v-else class="info-panel">
      <h1>Learner avatar selection</h1>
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
import { computed, nextTick, onMounted, ref } from "vue";
import { useRouter } from "vue-router";

import { useLoginStore } from "../stores/login";

const router = useRouter();
const store = useLoginStore();
const learnerHeading = ref<HTMLElement>();

const AVATAR_ICONS: Record<string, string> = {
  lion: "🦁",
  panda: "🐼",
  fox: "🦊",
  owl: "🦉",
  tiger: "🐯",
  elephant: "🐘",
  bear: "🐻",
  rabbit: "🐰",
  cat: "🐱",
  dog: "🐶",
};

const teacherName = computed(() => {
  const teacher = store.teacher;
  if (!teacher) {
    return "";
  }
  const fullName = `${teacher.first_name} ${teacher.last_name}`.trim();
  return fullName || teacher.username;
});

function avatarIcon(avatarKey: string): string {
  return AVATAR_ICONS[avatarKey.toLowerCase()] ?? "🙂";
}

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
  if (await store.selectLearner(learnerId)) {
    await nextTick();
    learnerHeading.value?.focus();
  }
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
