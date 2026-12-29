<template>
  <main class="page-card sign-in-card">
    <h1>Teacher sign in</h1>
    <p class="hint">
      Sign in to open a classroom session or view learner reports.
    </p>

    <p v-if="reasonMessage" class="alert alert-error" role="alert">
      {{ reasonMessage }}
    </p>

    <section v-if="store.isAuthenticated" class="info-panel" aria-live="polite">
      <template v-if="store.role === 'teacher'">
        <p>
          Signed in as <strong>{{ teacherName }}</strong>.
        </p>
        <p v-if="store.hasActiveClassroomSession" class="status status-ok">
          Classroom session active.
        </p>
        <p v-else class="status">No classroom session is open.</p>

        <div class="actions-row">
          <RouterLink class="button button-secondary" to="/dashboard">Teacher dashboard</RouterLink>
          <button
            v-if="store.hasActiveClassroomSession"
            type="button"
            class="button"
            :disabled="store.loading"
            @click="enterAvatarSelection"
          >
            Enter avatar selection
          </button>
          <button
            type="button"
            :class="['button', { 'button-secondary': store.hasActiveClassroomSession }]"
            :disabled="store.loading"
            @click="openSession"
          >
            {{
              store.hasActiveClassroomSession
                ? "Open a new classroom session"
                : "Open authorised classroom session"
            }}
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
      </template>

      <template v-else>
        <p>A learner session is active on this device.</p>
        <p class="hint">
          Submit teacher credentials below to return to teacher mode.
        </p>
      </template>
    </section>

    <form class="auth-form" novalidate @submit.prevent="submitLogin">
      <h2>Teacher account</h2>

      <div class="field">
        <label for="username">Username</label>
        <input
          id="username"
          v-model.trim="username"
          name="username"
          type="text"
          autocomplete="username"
          required
          :disabled="store.loading"
        />
      </div>

      <div class="field">
        <label for="password">Password</label>
        <input
          id="password"
          v-model="password"
          name="password"
          type="password"
          autocomplete="current-password"
          required
          :disabled="store.loading"
        />
      </div>

      <p v-if="formError" class="alert alert-error" role="alert">
        {{ formError }}
      </p>
      <p v-else-if="store.error" class="alert alert-error" role="alert">
        {{ store.error }}
      </p>

      <div class="actions-row">
        <button type="submit" class="button" :disabled="store.loading">
          {{ store.loading ? "Signing in..." : "Sign in" }}
        </button>
      </div>
    </form>
  </main>
</template>

<script setup lang="ts">
/**
 * Functional teacher sign-in page for the User Login Module.
 *
 * Flow: teacher login -> open authorised classroom session -> avatar selection.
 * The page never opens a session automatically; a teacher action is required.
 * All credentials and session rules are validated again by the Django backend.
 */
import { computed, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";

import { useLoginStore } from "../stores/login";

const route = useRoute();
const router = useRouter();
const store = useLoginStore();

const username = ref("");
const password = ref("");
const formError = ref("");

const reasonMessages: Record<string, string> = {
  authentication_required: "Please sign in as a teacher to continue.",
  classroom_session_required:
    "Open an authorised classroom session before selecting a learner avatar.",
  session_expired: "Your session expired. Please sign in again.",
  not_authorized: "You are not authorised for that action. Please sign in again.",
  session_unavailable:
    "The classroom session could not be verified. Please sign in again.",
};

const reasonMessage = computed(() => {
  const reason = route.query.reason;
  return typeof reason === "string" ? reasonMessages[reason] ?? "" : "";
});

const teacherName = computed(() => {
  const teacher = store.teacher;
  if (!teacher) {
    return "";
  }
  const fullName = `${teacher.first_name} ${teacher.last_name}`.trim();
  return fullName || teacher.username;
});

onMounted(async () => {
  if (!store.isAuthenticated) {
    return;
  }
  try {
    // Restore server-side session state after a page refresh. This also lets a
    // teacher re-entering after child mode discover an already open session.
    await store.verifySession();
  } catch {
    formError.value = "Could not verify the saved session. Please sign in again.";
  }
});

async function submitLogin(): Promise<void> {
  formError.value = "";
  if (!username.value || !password.value) {
    formError.value = "Enter both username and password.";
    return;
  }

  const signedIn = await store.login(username.value, password.value);
  if (!signedIn) {
    return;
  }

  password.value = "";

  try {
    await store.verifySession();
  } catch {
    formError.value = "Signed in, but the classroom session could not be checked.";
  }

  if (route.query.reason) {
    // A successful sign-in makes the previous redirect reason stale.
    await router.replace({ name: "teacher-login" });
  }
}

async function openSession(): Promise<void> {
  formError.value = "";
  if (store.role !== "teacher" || !store.isAuthenticated) {
    formError.value = "Please sign in as a teacher first.";
    return;
  }

  const opened = await store.openClassroomSession();
  if (opened) {
    await router.push({ name: "avatar-selection" });
  }
}

async function enterAvatarSelection(): Promise<void> {
  if (store.hasActiveClassroomSession) {
    await router.push({ name: "avatar-selection" });
  }
}

async function signOut(): Promise<void> {
  formError.value = "";
  await store.logout();
  await router.replace({ name: "teacher-login" });
}
</script>
