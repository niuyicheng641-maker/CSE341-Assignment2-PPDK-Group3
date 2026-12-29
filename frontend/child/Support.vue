<script setup lang="ts">
import { ref, onBeforeUnmount, nextTick, watch } from "vue";
import { useRoute } from "vue-router";
import { useLoginStore } from "../loginPages";
import { quietMode, setQuiet } from "./support";

const prefs = useLoginStore().preferences;
setQuiet(prefs?.speech_enabled === false);
const dialog = ref<HTMLDialogElement>();
const resting = ref(false);
const message = ref("");
const choices = [
  ["🙋", "Help", "Please help me."],
  ["🍃", "Break", "I need a break."],
  ["🔁", "Repeat", "Please say that again."],
  ["💧", "Water", "I need water."],
  ["🚻", "Toilet", "I need the toilet."],
  ["✅", "All done", "I am all done."],
];
const seconds = ref(60);
let timer: number | undefined;
let previousQuiet = false;

function openBoard() {
  message.value = "";
  dialog.value?.showModal();
}
function say(phrase: string) {
  message.value = phrase;
  if (quietMode.value || !window.speechSynthesis) return;
  speechSynthesis.cancel();
  const voice = new SpeechSynthesisUtterance(phrase);
  voice.lang = "en-US";
  voice.rate = 0.55 + (prefs?.speech_rate ?? 4) * 0.09;
  speechSynthesis.speak(voice);
}
function startBreak() {
  window.dispatchEvent(new Event("ppdk:pause"));
  previousQuiet = quietMode.value;
  setQuiet(true);
  resting.value = true;
  seconds.value = 60;
  const end = Date.now() + 60000;
  timer = window.setInterval(() => {
    seconds.value = Math.max(0, Math.ceil((end - Date.now()) / 1000));
    if (!seconds.value) window.clearInterval(timer);
  }, 250);
  if (!dialog.value?.open) dialog.value?.showModal();
  nextTick(() => dialog.value?.querySelector("button")?.focus());
}
function reset() {
  window.clearInterval(timer);
  window.speechSynthesis?.cancel();
  if (resting.value) {
    setQuiet(previousQuiet);
    window.dispatchEvent(new Event("ppdk:resume"));
  }
  resting.value = false;
}
const route = useRoute();
watch(() => route.path, () => dialog.value?.close());
onBeforeUnmount(reset);
</script>

<template>
  <div class="support" :class="{ dark: prefs?.high_contrast }"
       :style="{ fontSize: Math.max(16, prefs?.font_size ?? 18) + 'px' }">
    <nav aria-label="Learning tools">
      <RouterLink to="/home"><span aria-hidden="true">🏡</span>Home</RouterLink>
      <button @click="openBoard"><span aria-hidden="true">💬</span>Talk</button>
      <button @click="startBreak"><span aria-hidden="true">🍃</span>Break</button>
      <button :aria-pressed="quietMode" @click="setQuiet(!quietMode)">
        <span aria-hidden="true">{{ quietMode ? '🔇' : '🔊' }}</span>Quiet
      </button>
    </nav>
    <dialog ref="dialog" aria-labelledby="support-title" @close="reset">
      <template v-if="resting">
        <h2 id="support-title">Take a break</h2>
        <p role="status">{{ seconds ? "Rest for a moment." : "Come back when you’re ready." }}</p>
        <div class="clock" :style="{ '--left': seconds * 6 + 'deg' }">
          <b role="timer">{{ seconds }} s</b>
        </div>
        <button @click="dialog?.close()">I'm ready</button>
      </template>
      <template v-else>
        <h2 id="support-title">I want to say…</h2>
        <p role="status">{{ message || "Choose a picture." }}</p>
        <div class="choices">
          <button v-for="[icon, label, phrase] in choices" :key="label"
            @click="label === 'Break' ? startBreak() : say(phrase)">
            <span aria-hidden="true">{{ icon }}</span>{{ label }}
          </button>
        </div>
        <button @click="dialog?.close()">Back</button>
      </template>
    </dialog>
  </div>
</template>

<style scoped>
.support { --paper:white; --text:#134f43; --fill:#e6f5ed; --accent:#14664f;
  background:var(--paper); color:var(--text); font-family:Nunito,sans-serif;
  position:sticky; top:0; z-index:20; border-bottom:2px solid var(--accent) }
.dark { --paper:#101820; --text:white; --fill:#223443; --accent:#ffe379 }
nav,.choices { display:grid; gap:.45em; grid-template-columns:repeat(4,minmax(0,1fr)); max-width:36em; margin:auto; padding:.45em }
.support :is(a,button) { display:flex; flex-direction:column; align-items:center; justify-content:center;
  font:inherit; font-weight:900; line-height:1.25; min-height:56px; padding:.3em; text-decoration:none;
  cursor:pointer; touch-action:manipulation; background:var(--fill); color:var(--text); border:2px solid var(--accent);
  border-radius:.75em; overflow-wrap:anywhere; min-width:0 }
.support :is(a,button):focus-visible { outline:3px solid var(--accent); outline-offset:2px }
.support button[aria-pressed=true],.support button:active { background:var(--accent); color:var(--paper) }
dialog { background:var(--paper); color:var(--text); text-align:center; border:0; border-radius:1.25em;
  padding:1em; width:min(28em,96vw); max-height:94dvh; font:inherit }
dialog::backdrop { background:#071e24ed }
dialog > button { margin:1em auto 0; width:100% }
.choices { grid-template-columns:repeat(2,minmax(0,1fr)); padding:0 }
.choices span { font-size:2em }
.clock { display:grid; place-items:center; margin:1em auto; width:8em; height:8em; border-radius:50%;
  background:conic-gradient(var(--accent) var(--left),var(--fill) 0) }
.clock b { display:grid; place-items:center; border-radius:50%; width:4em; height:4em; background:var(--paper); font-size:1.5em }
@media(max-width:480px) { nav { font-size:min(1em,4.6vw); gap:5px } }
</style>
