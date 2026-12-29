<template>
  <main class="page-card sign-in-card">
    <h1 ref="heading" tabindex="-1">
      {{ teacherSignedIn ? 'Your classroom' : 'Teacher sign in' }}
    </h1>
    <p v-if="checking" role="status" class="hint">Checking your classroom…</p>
    <section v-else-if="verificationFailed" class="session-actions">
      <p class="alert alert-error" role="alert">
        We couldn't check your session. Check your connection and try again.
      </p>
      <button type="button" class="button" @click="checkSession">Try again</button>
      <button type="button" class="button button-secondary" @click="forgetSession">
        Return to sign in
      </button>
    </section>

    <section v-else-if="teacherSignedIn" class="teacher-account">
      <p class="signed-in" role="status">
        <Icon name="check" />
        <span>Signed in as <strong>{{ teacherName }}</strong>.</span>
      </p>
      <p class="hint">
        {{ store.hasActiveClassroomSession
          ? "Your classroom is open. Choose a learner to start."
          : "Open a classroom session to let learners choose their pictures." }}
      </p>
      <p v-if="store.error" class="alert alert-error" role="alert">{{ store.error }}</p>
      <div class="session-actions">
        <button
          class="button continue"
          type="button"
          :disabled="store.loading"
          @click="continueToLearners"
        >
          {{ store.hasActiveClassroomSession
            ? "Enter avatar selection"
            : "Open authorised classroom session" }}
          <Icon name="go" />
        </button>
        <RouterLink class="button button-secondary" to="/dashboard">Teacher dashboard</RouterLink>
      </div>
      <div class="account-footer">
        <details v-if="store.hasActiveClassroomSession">
          <summary>Restart classroom</summary>
          <p>Starting a new session signs current learners out.</p>
          <button class="button button-secondary" type="button" :disabled="store.loading" @click="openSession">
            Open a new classroom session
          </button>
        </details>
        <button class="sign-out" type="button" :disabled="store.loading" @click="signOut">Sign out</button>
      </div>
    </section>

    <template v-else>
      <p class="hint">
        {{ store.role === 'child'
          ? "A learner is signed in. Enter your teacher details to switch accounts."
          : "Use your classroom teacher account to start a session or view reports." }}
      </p>
      <p v-if="reasonMessage && !loginError" class="alert alert-error" role="alert">
        {{ reasonMessage }}
      </p>
      <form class="auth-form" novalidate @submit.prevent="submitLogin">
        <div class="field">
          <label for="username">Username</label>
          <input
            id="username" ref="usernameInput" v-model.trim="username" name="username"
            type="text" autocomplete="username" autocapitalize="none" spellcheck="false"
            required :disabled="store.loading"
            :aria-describedby="loginError ? 'login-error' : undefined"
          />
        </div>
        <div class="field">
          <label for="password">Password</label>
          <div class="password-wrap">
            <input
              id="password" ref="passwordInput" v-model="password" name="password"
              :type="reveal ? 'text' : 'password'" autocomplete="current-password"
              autocapitalize="none" spellcheck="false" required :disabled="store.loading"
              :aria-describedby="loginError ? 'login-error' : undefined"
              @keydown="checkCapsLock" @keyup="checkCapsLock" @blur="capsLock = false"
            />
            <button type="button" class="reveal" aria-controls="password"
              :aria-label="reveal ? 'Hide password' : 'Show password'"
              :disabled="store.loading" @click="reveal = !reveal">
              {{ reveal ? "Hide" : "Show" }}
            </button>
          </div>
          <p v-if="capsLock" role="status" class="caps">Caps Lock is on.</p>
        </div>
        <p v-if="loginError" id="login-error" class="alert alert-error" role="alert">{{ loginError }}</p>
        <button type="submit" class="button" :disabled="store.loading">
          {{ store.loading ? "Signing in…" : "Sign in" }}
        </button>
      </form>
    </template>
  </main>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import Icon from "../../garden/Icon.vue";
import { useLoginStore } from "../stores/login";

const route = useRoute();
const router = useRouter();
const store = useLoginStore();
const username = ref("");
const password = ref("");
const usernameInput = ref<HTMLInputElement>();
const passwordInput = ref<HTMLInputElement>();
const heading = ref<HTMLElement>();
const reveal = ref(false);
const capsLock = ref(false);
const checking = ref(store.isAuthenticated);
const verificationFailed = ref(false);
const loginError = ref("");
const teacherSignedIn = computed(() => store.isAuthenticated && store.role === "teacher");

const reasonMessages: Record<string, string> = {
  authentication_required: "Please sign in as a teacher to continue.",
  classroom_session_required: "Open a classroom session before selecting a learner.",
  session_expired: "Your session expired. Please sign in again.",
  not_authorized: "You are not authorised to perform this action.",
  session_unavailable: "The classroom session could not be verified. Please sign in again.",
};
const reasonMessage = computed(() => {
  const reason = route.query.reason;
  return typeof reason === "string" ? reasonMessages[reason] ?? "" : "";
});
const teacherName = computed(() => {
  const teacher = store.teacher;
  if (!teacher) return "";
  return `${teacher.first_name} ${teacher.last_name}`.trim() || teacher.username;
});

function checkCapsLock(event: KeyboardEvent) {
  capsLock.value = event.getModifierState("CapsLock");
}

async function checkSession() {
  checking.value = true;
  verificationFailed.value = false;
  try {
    // A teacher may be authenticated with no active classroom. Do not open
    // a second session before we know whether one already exists.
    await store.verifySession();
    if (route.query.reason && store.role === "teacher") {
      await router.replace({ name: "teacher-login" });
    }
  } catch {
    verificationFailed.value = true;
  } finally {
    checking.value = false;
    await nextTick();
    heading.value?.focus();
  }
}

onMounted(() => {
  if (store.isAuthenticated) void checkSession();
});

async function submitLogin() {
  if (store.loading || checking.value) return;
  loginError.value = "";
  reveal.value = false;
  if (!username.value || !password.value) {
    loginError.value = "Enter both username and password.";
    await nextTick();
    (username.value ? passwordInput : usernameInput).value?.focus();
    return;
  }
  const signedIn = await store.login(username.value, password.value);
  if (!signedIn) {
    loginError.value = store.error || "Sign-in failed. Please try again.";
    await nextTick();
    passwordInput.value?.focus();
    passwordInput.value?.select();
    return;
  }
  password.value = "";
  await checkSession();
}

async function continueToLearners() {
  if (store.hasActiveClassroomSession) {
    await router.push({ name: "avatar-selection" });
  } else {
    await openSession();
  }
}

async function openSession() {
  if (teacherSignedIn.value && await store.openClassroomSession()) {
    await router.push({ name: "avatar-selection" });
  }
}

async function forgetSession() {
  store.clearSession();
  await returnToForm();
}

async function returnToForm() {
  verificationFailed.value = false;
  password.value = "";
  username.value = "";
  loginError.value = "";
  await router.replace({ name: "teacher-login" });
  await nextTick();
  usernameInput.value?.focus();
}

async function signOut() {
  await store.logout();
  await returnToForm();
}
</script>

<style scoped>
h1:focus { outline: none }
.password-wrap { position:relative }
.welcome .password-wrap input { padding-right:5em }
.reveal, .sign-out, summary {
  font:inherit; font-weight:800; color:#095844; background:none;
  border:0; min-height:44px; cursor:pointer; padding:.6em .4em;
}
.reveal { position:absolute; right:.4em; top:50%; transform:translateY(-50%); border-radius:.6em; min-width:4em }
.reveal:hover, .sign-out:hover, summary:hover { text-decoration:underline }
.caps { color:#824900; margin:.25em 0 0 }
.signed-in { display:flex; align-items:center; gap:.6em; padding:.75em; background:#e6f6e9; border-radius:16px; color:#135941 }
.signed-in svg, .continue svg { flex-shrink:0 }
.session-actions { display:grid; gap:.75em; margin-top:1.4em }
.continue { gap:.5em; box-shadow:0 4px #094c40 }
.welcome .session-actions a { box-shadow:none; font-size:1em; margin:0 }
.account-footer { display:flex; align-items:flex-start; flex-wrap:wrap; margin-top:1em; gap:.5em }
.sign-out { margin-left:auto }
summary:focus-visible { outline:3px solid #095844; outline-offset:2px }
details[open] { width:100% }
details p { margin:0 0 .6em }
</style>
