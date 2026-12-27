<template>
  <main class="m4-page counting-page">
    <header class="m4-page-head">
      <h1>Count the dots</h1>
      <RouterLink class="m4-btn secondary" to="/avatars">Learner home</RouterLink>
    </header>
    <SyncStatus />

    <section v-if="!result" class="m4-panel" aria-labelledby="counting-question">
      <p class="m4-muted">Question {{ index + 1 }} of {{ questions.length }}</p>
      <h2 id="counting-question" ref="questionHeading" tabindex="-1">How many dots?</h2>
      <div class="counting-dots" role="group" aria-label="Dots to count">
        <span v-for="dot in question.dots" :key="dot" role="img" aria-label="Dot"></span>
      </div>
      <div class="counting-choices" role="group" aria-label="Choose a number">
        <button
          v-for="choice in question.choices"
          :key="choice"
          type="button"
          class="m4-btn secondary"
          :aria-pressed="answer === choice"
          :disabled="answer !== null"
          @click="choose(choice)"
        >
          {{ choice }}
        </button>
      </div>
      <p class="counting-feedback" role="status">
        <template v-if="answer !== null">
          {{ answer === question.dots ? "That's right!" : `There are ${question.dots} dots.` }}
        </template>
      </p>
      <button v-if="answer !== null" ref="nextButton" type="button" class="m4-btn" @click="advance">
        {{ index + 1 === questions.length ? "Finish practice" : "Next question" }}
      </button>
    </section>

    <section v-else class="m4-panel" aria-labelledby="counting-finished">
      <h2 id="counting-finished" ref="finishHeading" tabindex="-1">Practice complete</h2>
      <p>You got {{ correct }} out of {{ questions.length }} correct.</p>
      <p v-if="saving" role="status">Saving your result…</p>
      <p v-if="saved" class="m4-success" role="status">Result saved on this device.</p>
      <p v-if="error" class="m4-error" role="alert">{{ error }}</p>
      <div class="m4-actions">
        <button v-if="error" type="button" class="m4-btn" @click="save">Retry saving</button>
        <template v-if="saved">
          <button type="button" class="m4-btn" @click="restart">Practice again</button>
          <RouterLink v-if="online" class="m4-btn secondary" to="/progress/me">My progress</RouterLink>
        </template>
      </div>
    </section>
  </main>
</template>

<script setup lang="ts">
import { computed, nextTick, ref } from "vue";
import { RouterLink } from "vue-router";
import {
  getProgressScope, newCompletionId, submitActivityCompletion, SyncStatus, useProgressSync,
  type ActivityResult,
} from "../progressPages";

const questions = [
  { dots: 2, choices: [1, 2, 3] },
  { dots: 4, choices: [4, 3, 5] },
  { dots: 5, choices: [6, 4, 5] },
] as const;

const scope = getProgressScope();
const { online } = useProgressSync();
const index = ref(0);
const answer = ref<number | null>(null);
const correct = ref(0);
const question = computed(() => questions[index.value]);
const questionHeading = ref<HTMLElement>();
const finishHeading = ref<HTMLElement>();
const nextButton = ref<HTMLButtonElement>();
const result = ref<ActivityResult>();
const saving = ref(false);
const saved = ref(false);
const error = ref("");
let startedAt = performance.now();
let completionId = newCompletionId();

async function choose(choice: number) {
  if (answer.value !== null) return;
  answer.value = choice;
  if (choice === question.value.dots) correct.value++;
  await nextTick();
  nextButton.value?.focus();
}

async function advance() {
  if (answer.value === null || result.value) return;
  if (index.value + 1 < questions.length) {
    index.value++;
    answer.value = null;
    await nextTick();
    questionHeading.value?.focus();
    return;
  }

  result.value = {
    completion_id: completionId,
    activity_id: "member4-practice-counting",
    category: "mathematics",
    score: Math.round(correct.value / questions.length * 100),
    duration_seconds: Math.min(86400, Math.floor((performance.now() - startedAt) / 1000)),
    completed_at: new Date().toISOString(),
  };
  const delivery = save();
  await nextTick();
  finishHeading.value?.focus();
  await delivery;
}

async function save() {
  if (!result.value || saving.value || saved.value) return;
  if (!scope) {
    error.value = "Ask a teacher to reopen your learner session.";
    return;
  }
  saving.value = true;
  error.value = "";
  try {
    await submitActivityCompletion(result.value, scope);
    saved.value = true;
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : "Could not save your result. Try again.";
  } finally {
    saving.value = false;
  }
}

async function restart() {
  if (!saved.value) return;
  completionId = newCompletionId();
  startedAt = performance.now();
  index.value = 0;
  correct.value = 0;
  answer.value = null;
  result.value = undefined;
  saved.value = false;
  error.value = "";
  await nextTick();
  questionHeading.value?.focus();
}
</script>

<style scoped>
.counting-page { width: min(100%, 47rem); margin-inline: auto; }
.counting-dots {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  justify-items: center;
  gap: 1rem;
  max-width: 20rem;
  padding: 1.25rem;
  margin-block: 1rem;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--tint);
}
.counting-dots span {
  width: min(100%, 2.75rem);
  aspect-ratio: 1;
  border-radius: 50%;
  background: var(--accent);
}
.counting-choices { display: flex; flex-wrap: wrap; gap: .7rem; }
.counting-choices button { min-width: 4rem; min-height: 4rem; font-size: 1.3em; }
.counting-choices [aria-pressed="true"] { background: var(--accent); color: var(--on-accent); opacity: 1; }
.counting-feedback { min-height: 1.55em; margin-top: .7em; font-weight: 650; }
</style>
