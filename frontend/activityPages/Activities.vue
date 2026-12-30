<script setup lang="ts">
import { computed, ref, nextTick, onMounted, onUnmounted } from "vue";
import { useRouter } from "vue-router";
import { useLoginStore } from "../loginPages";
import { useActivityClock } from "../child/useActivityClock";
import { quietMode } from "../child/support";
import Picture from "../child/Picture.vue";
import Icon from "../garden/Icon.vue";
import { badge, difficulty, group, tile, lessonArt as artwork } from "../garden/collection";
import Result from "../rewardPages/Result.vue";
import {
  request,
  newId,
  queue,
  pending,
  acknowledge,
  type Exercise,
  type Receipt,
} from "./client";
import "./learning.css";
const login = useLoginStore(),
  router = useRouter();
const learner = login.activeLearner!.id;
const prefs = login.preferences;
const exercises = ref<Exercise[]>([]),
  stars = ref(0),
  current = ref<Exercise>(),
  index = ref(0);
const level = ref(1),
  shelf = ref(false),
  reduced = ref(window.matchMedia("(prefers-reduced-motion: reduce)").matches);
const done = ref<string[]>([]);
const levels = ["Start", "Practise", "Challenge"];
const visible = computed(() =>
  exercises.value.filter((e) => difficulty(e.code) === level.value),
);
const tracks = computed(() =>
  exercises.value.filter((e) => difficulty(e.code) === 1),
);
const earned = computed(() => new Set(done.value.map(group)));
const fullGarden = computed(
  () =>
    tracks.value.length > 0 &&
    tracks.value.every((t) => earned.value.has(t.code)),
);
const earnedCount = computed(
  () =>
    tracks.value.filter((t) => earned.value.has(t.code)).length +
    Number(fullGarden.value),
);
const freshBadge = ref("");
const stage = ref<HTMLElement>();
function announcePage() {
  nextTick(() => {
    stage.value?.focus({ preventScroll: true });
    window.scrollTo(0, 0);
  });
}
function showShelf() {
  window.speechSynthesis?.cancel();
  current.value = undefined;
  shelf.value = true;
  if (!window.location.search.includes("view=badges")) {
    window.history.pushState({ ...(window.history.state ?? {}), gardenView: "badges" }, "", `${window.location.pathname}?view=badges`);
  }
  announcePage();
}
const answers = ref<number[][]>([]),
  chosen = ref<number>(),
  finished = ref(false),
  receipt = ref<Receipt>();
const step = computed(() => current.value?.steps[index.value]);
const right = computed(
  () => chosen.value !== undefined && chosen.value === step.value?.correct,
);
const score = computed(
  () => answers.value.filter((a) => a.length === 1).length,
);
const estimate = computed(
  () =>
    1 +
    Number(score.value * 2 >= answers.value.length) +
    Number(score.value === answers.value.length),
);
const muted = quietMode,
  contrast = ref(!!prefs?.high_contrast);
const loading = ref(false),
  error = ref(""),
  syncing = ref(false),
  count = ref(pending(learner).length),
  volatile = ref(false);
const clock = useActivityClock();
let key = "",
  alive = true,
  audio: AudioContext | undefined;
function speak(text: string) {
  if (muted.value || !window.speechSynthesis) return;
  speechSynthesis.cancel();
  const msg = new SpeechSynthesisUtterance(text);
  msg.lang = "en-US";
  msg.rate = 0.55 + (prefs?.speech_rate ?? 4) * 0.09;
  speechSynthesis.speak(msg);
}
function prepareAudio() {
  if (muted.value || !window.AudioContext) return;
  try {
    audio ??= new AudioContext({ latencyHint: "interactive" });
    void audio.resume().catch(() => {});
  } catch { /* Keep all visual cues available on devices without audio. */ }
}
function tone(ok: boolean) {
  if (muted.value || !window.AudioContext) return;
  try {
    if (!audio) prepareAudio();
    if (!audio) return;
    const o = audio.createOscillator(),
      g = audio.createGain(),
      t = audio.currentTime;
    o.frequency.value = ok ? 523 : 330;
    o.frequency.setValueAtTime(ok ? 784 : 294, t + 0.12);
    g.gain.value = 0.06;
    g.gain.exponentialRampToValueAtTime(0.001, t + 0.35);
    o.connect(g).connect(audio.destination);
    o.start();
    o.stop(t + 0.36);
  } catch {
    /* visual feedback remains available */
  }
}
function quiet(value: boolean) {
  if (!value && current.value) prepareAudio();
  if (value) {
    window.speechSynthesis?.cancel();
    void audio?.suspend();
  }
}
function quietEvent(event: Event) {
  quiet(Boolean((event as CustomEvent).detail));
}
function handle(e: unknown) {
  if (!alive) return;
  if (e instanceof Error && ["401", "403"].includes(e.message)) {
    login.clearSession();
    void router.replace("/login?reason=authentication_required");
  } else
    error.value =
      e instanceof Error && ["400", "404"].includes(e.message)
        ? "Please ask your teacher to check this activity."
        : "Could not connect. Try again when online.";
}
async function load() {
  if (loading.value) return;
  loading.value = true;
  error.value = "";
  try {
    const data = await request<{
      activities: Exercise[];
      stars: number;
      completed: string[];
    }>("", login.accessToken!);
    exercises.value = data.activities;
    stars.value = data.stars;
    done.value = data.completed ?? [];
    if (!data.activities.length)
      error.value =
        "No activities yet. Ask your teacher to load the activities.";
  } catch (e) {
    handle(e);
  } finally {
    loading.value = false;
  }
  if (alive) await sync();
}
let syncAgain = false;
async function sync() {
  if (syncing.value) {
    syncAgain = true;
    return;
  }
  if (!alive || !login.accessToken || login.activeLearner?.id !== learner)
    return;
  syncing.value = true;
  try {
    for (const item of pending(learner)) {
      if (!alive || login.activeLearner?.id !== learner) break;
      const r = await request<Receipt>("/complete", login.accessToken!, item);
      acknowledge(item.attempt_id);
      if (key === r.attempt_id) {
        receipt.value = r;
        if (current.value && !earned.value.has(group(r.activity_id)))
          freshBadge.value = badge(current.value);
      }
      if (!done.value.includes(r.activity_id)) done.value.push(r.activity_id);
      stars.value = r.balance;
      window.dispatchEvent(
        new CustomEvent("ppdk:activity-completed", { detail: r }),
      );
    }
  } catch (e) {
    handle(e);
  } finally {
    syncing.value = false;
    if (syncAgain) {
      syncAgain = false;
      queueMicrotask(sync);
    }
    count.value = pending(learner).length;
    if (!count.value && exercises.value.length) {
      error.value = "";
      volatile.value = false;
    }
  }
}
function internet() {
  if (exercises.value.length) void sync();
  else void load();
}
function syncViewFromHistory() {
  window.speechSynthesis?.cancel();
  const params = new URLSearchParams(window.location.search);
  const code = params.get("activity");
  if (code) {
    const match = exercises.value.find((e) => e.code === code);
    if (match) {
      if (current.value?.code !== match.code) {
        freshBadge.value = "";
        level.value = difficulty(match.code);
        shelf.value = false;
        current.value = match;
        finished.value = false;
        receipt.value = undefined;
        index.value = 0;
        chosen.value = undefined;
        answers.value = match.steps.map(() => []);
        clock.restart();
        key = newId();
        speak(match.steps[0].prompt);
        requestAnimationFrame(() => { if (alive && current.value === match) prepareAudio(); });
      }
      announcePage();
      return;
    }
  }
  if (params.get("view") === "badges") {
    current.value = undefined;
    shelf.value = true;
    announcePage();
    return;
  }
  current.value = undefined;
  shelf.value = false;
  announcePage();
}
onMounted(() => {
  void load();
  window.addEventListener("online", internet);
  window.addEventListener("ppdk:quiet", quietEvent);
  window.addEventListener("popstate", syncViewFromHistory);
});
onUnmounted(() => {
  alive = false;
  window.removeEventListener("online", internet);
  window.removeEventListener("ppdk:quiet", quietEvent);
  window.removeEventListener("popstate", syncViewFromHistory);
  window.speechSynthesis?.cancel();
  void audio?.close();
});
function start(ex: Exercise) {
  freshBadge.value = "";
  level.value = difficulty(ex.code);
  shelf.value = false;
  current.value = ex;
  const targetSearch = `?activity=${encodeURIComponent(ex.code)}`;
  if (window.location.search !== targetSearch) {
    window.history.pushState({ ...(window.history.state ?? {}), gardenView: "activity", code: ex.code }, "", `${window.location.pathname}${targetSearch}`);
  }
  announcePage();
  finished.value = false;
  receipt.value = undefined;
  index.value = 0;
  chosen.value = undefined;
  answers.value = ex.steps.map(() => []);
  clock.restart();
  key = newId();
  speak(ex.steps[0].prompt);
  requestAnimationFrame(() => { if (alive && current.value === ex) prepareAudio(); });
}
function home() {
  window.speechSynthesis?.cancel();
  if (window.history.state?.gardenView) {
    window.history.back();
    return;
  }
  if (window.location.search) {
    window.history.replaceState({ ...(window.history.state ?? {}), gardenView: undefined, code: undefined }, "", window.location.pathname);
  }
  current.value = undefined;
  shelf.value = false;
  announcePage();
}
function choose(i: number) {
  if (right.value || finished.value) return;
  const list = answers.value[index.value];
  if (list.length < 49 || i === step.value!.correct) list.push(i);
  chosen.value = i;
  if (right.value)
    nextTick(() =>
      document
        .querySelector<HTMLButtonElement>(".play .primary")
        ?.focus({ preventScroll: true }),
    );
  tone(right.value);
  speak(right.value ? "Great job!" : "Try again.");
}
function next() {
  if (!right.value || finished.value || !current.value) return;
  if (index.value + 1 < current.value.steps.length) {
    chosen.value = undefined;
    index.value++;
    announcePage();
    speak(step.value!.prompt);
    return;
  }
  finished.value = true;
  announcePage();
  speak("Well done! You finished!");
  const durable = queue({
    duration_seconds: clock.seconds(),
    attempt_id: key,
    learner_id: learner,
    activity_id: current.value.code,
    answers: answers.value,
  });
  if (!durable) volatile.value = true;
  count.value = pending(learner).length;
  void sync();
}
</script>
<template>
  <main
    class="garden"
    :class="{ contrast, reduced }"
    :style="{ fontSize: Math.max(18, prefs?.font_size ?? 18) + 'px' }"
  >
    <header>
      <div class="frame nav">
        <button v-if="current || shelf" class="back" @click="home">
          <Icon name="back" /> Activities
        </button>
        <div v-else class="library-title">
          <RouterLink class="back" to="/home" aria-label="Back to home">
            <Icon name="back" /> Back
          </RouterLink>
          <Picture name="book" />
          <div>
            <h1>Play &amp; learn</h1>
            <p>Choose a level, then a picture.</p>
          </div>
        </div>
        <div class="tools">
          <strong class="bank" title="Saved stars"
            ><img src="../garden/art/star.svg" alt="Stars" />{{ stars }}</strong
          >
          <button
            aria-label="High contrast"
            title="High contrast"
            :aria-pressed="contrast"
            @click="contrast = !contrast"
          >
            <Icon name="contrast" />
          </button>

          <button
            aria-label="Reduce motion"
            title="Reduce motion"
            :aria-pressed="reduced"
            @click="reduced = !reduced"
          >
            <Icon :name="reduced ? 'play' : 'pause'" />
          </button>
          <RouterLink aria-label="Profile" title="Profile" to="/avatars"
            ><Icon name="person"
          /></RouterLink>
        </div>
      </div>
    </header>
    <div class="frame stage" ref="stage" tabindex="-1">
      <div v-if="count || error" class="notice" role="status">
        {{ count ? count + " waiting to save. " : ""
        }}{{ volatile ? "Keep this page open. " : "" }}{{ error }}
        <button :disabled="syncing || loading" @click="internet">
          {{ syncing ? "Saving…" : "Retry" }}
        </button>
      </div>
      <template v-if="!current && !shelf">
        <div class="toolbar">
          <div role="group" aria-label="Difficulty" class="levels">
            <button
              v-for="(label, i) in levels"
              :key="label"
              :aria-pressed="level === i + 1"
              @click="level = i + 1"
            >
              <b>{{ i + 1 }}</b>{{ label }}
            </button>
          </div>
          <span class="summary" v-if="visible.length"
            >{{ visible.filter((ex) => done.includes(ex.code)).length }} of
            {{ visible.length }} complete</span
          >
        </div>
        <p v-if="loading" role="status">Loading activities…</p>
        <div class="cards">
          <button
            v-for="ex in visible"
            :key="ex.code"
            :data-art="tile(ex.code)"
            @click="start(ex)"
          >
            <span class="illustration"
              ><Picture class="lesson-art" :name="artwork[tile(ex.code)] ?? 'flower'" /><span
                v-if="done.includes(ex.code)"
                class="tick"
                role="img" aria-label="Completed"
                ><Icon name="check" /></span
            ></span>
            <span class="cardtext"
              ><span
                ><small>{{ ex.category }}</small
                ><b>{{ ex.title }}</b></span
              ><Icon name="go"
            /></span>
          </button>
          <button class="trophy" @click="showShelf" data-art="8">
            <span class="illustration"
              ><Picture class="lesson-art" name="trophy"
            /></span>
            <span class="cardtext"
              ><span
                ><small
                  >{{ earnedCount }} of {{ tracks.length + 1 }} earned</small
                ><b>My badges</b></span
              ><Icon name="go"
            /></span>
          </button>
        </div>
      </template>
      <section v-else-if="shelf" class="shelf">
        <h1>My badges</h1>
        <p>Finish any level of an activity to collect its badge.</p>
        <div class="medals">
          <article
            v-for="ex in tracks"
            :key="ex.code"
            :data-art="tile(ex.code)"
            :class="{ won: earned.has(ex.code) }"
          >
            <Picture class="lesson-art" :name="artwork[tile(ex.code)] ?? 'flower'" />
            <h2>{{ badge(ex) }}</h2>
            <span v-if="earned.has(ex.code)" class="earned"
              ><Icon name="check" /> Earned</span
            >
            <button v-else @click="start(ex)">{{ ex.title }} →</button>
          </article>
          <article :class="{ won: fullGarden }" data-art="8">
            <Picture class="lesson-art" name="trophy" />
            <h2>Garden Champion</h2>
            <span v-if="fullGarden" class="earned"
              ><Icon name="check" /> Earned</span
            ><span v-else
              >Collect all {{ tracks.length }} activity badges.</span
            >
          </article>
        </div>
      </section>
      <Result
        v-else-if="current && finished"
        :badge="freshBadge"
        :picture="artwork[tile(current.code)] ?? 'flower'"
        :stars="receipt?.stars ?? estimate"
        :saved="!!receipt"
        :score="score"
        :total="answers.length"
        @again="start(current)"
        @home="home"
        @badges="showShelf"
      />
      <section
        v-else-if="current && step"
        class="play"
        :data-art="tile(current.code)"
      >
        <div class="progress">
          <span>{{ current.title }}</span><span
            >Level {{ level }} · {{ index + 1 }} /
            {{ current.steps.length }}</span
          >
        </div>
        <div class="track">
          <i
            v-for="n in current.steps.length"
            :key="n"
            :class="{ lit: n <= index + 1 }"
          ></i>
        </div>
        <h1 aria-live="polite">{{ step.prompt }}</h1>
        <div
          class="picture"
          :class="{ long: step.picture.length > 11 }"
          :key="index"
        >
          {{ step.picture }}
        </div>
        <div
          class="choices"
          :class="{ compact: step.choices.every((c) => c.label.length <= 4) }"
          :key="'choices' + index"
        >
          <button
            v-for="(opt, i) in step.choices"
            :key="i"
            :aria-pressed="chosen === i"
            :class="{ picked: chosen === i, good: chosen === i && right }"
            :disabled="right"
            @click="choose(i)"
          >
            <span v-if="opt.icon" aria-hidden="true">{{ opt.icon }}</span>{{
              opt.label
            }}
            <img
              v-if="right && chosen === i"
              class="pop"
              alt=""
              src="../garden/art/star.svg"
            />
          </button>
        </div>
        <div class="row">
          <button v-if="!muted" @click="speak(step.prompt)">
            <Icon name="sound" /> Listen
          </button>
          <strong role="status">{{
            chosen === undefined ? "" : right ? "✓ Great job!" : "Try again"
          }}</strong>
          <button v-if="right" class="primary" @click="next">
            {{ index + 1 === current.steps.length ? "Finish" : "Next"
            }}<Icon name="go" />
          </button>
        </div>
      </section>
    </div>
  </main>
</template>

<style scoped>
.library-title { display:flex; gap:.7em; align-items:center }
.library-title .picture { width:3em }
.garden .library-title h1 { font-size:1.6em; line-height:1.13 }
.garden .library-title p { color:var(--muted); margin:.15em 0 0; font-size:max(.88em,16px); font-weight:750 }
.garden .stage > .toolbar:first-child { margin-top:0 }
@media(max-width:570px) {
  .library-title .picture { display:none }
  .library-title { text-align:center }
  .garden .library-title h1 { font-size:1.3em }
}
.illustration .lesson-art { position:absolute; height:98% }
article .lesson-art { width:min(100%,120px) }
</style>
