<script setup lang="ts">
import { ref, onBeforeUnmount, nextTick, watch } from "vue";
import Picture from "./Picture.vue";
import ToolIcon from "./ToolIcon.vue";
import { useRoute } from "vue-router";
import { useLoginStore } from "../loginPages";
import { quietMode, setQuiet } from "./support";

// Cache the communication pictures during the online session, before first use.
import requestsUrl from "./requests.png";
const requestPictures = new Image();
requestPictures.src = requestsUrl;
const prefs = useLoginStore().preferences;
const offline = ref(!navigator.onLine);
const interrupted = ref(false);
function updateNetwork() {
  offline.value = !navigator.onLine;
  interrupted.value = false;
}
function connectionError() { interrupted.value = true; }
window.addEventListener("ppdk:connection-error", connectionError);
window.addEventListener("online", updateNetwork);
window.addEventListener("offline", updateNetwork);
setQuiet(prefs?.speech_enabled === false);
const dialog = ref<HTMLDialogElement>();
const resting = ref(false);
const message = ref("");
const choices = [
  ["Help", "Please help me."],
  ["Break", "I need a break."],
  ["Repeat", "Please say that again."],
  ["Water", "I need water."],
  ["Toilet", "I need the toilet."],
  ["All done", "I am all done."],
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
function closePanel() {
  reset();
  dialog.value?.close();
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
watch(() => route.path, () => {
  interrupted.value = false;
  closePanel();
});
onBeforeUnmount(() => {
  reset();
  window.removeEventListener("ppdk:connection-error", connectionError);
  window.removeEventListener("online", updateNetwork);
  window.removeEventListener("offline", updateNetwork);
});
</script>

<template>
  <div class="support" :class="{ dark: prefs?.high_contrast }"
       :style="{ fontSize: Math.max(16, prefs?.font_size ?? 18) + 'px' }">
    <div class="tools">
      <RouterLink class="brand brand-home" to="/home" aria-label="Learning Garden home"><img src="../garden/art/sprout.svg" alt="" />Learning Garden</RouterLink>
      <nav aria-label="Learning tools">
        <RouterLink to="/home"><ToolIcon name="Home" />Home</RouterLink>
        <button @click="openBoard" aria-haspopup="dialog"><ToolIcon name="Talk" />Talk</button>
        <button @click="startBreak" aria-haspopup="dialog"><ToolIcon name="Break" />Break</button>
        <button :aria-pressed="quietMode" @click="setQuiet(!quietMode)">
          <ToolIcon :name="quietMode ? 'Muted' : 'Sound'" />Quiet
        </button>
      </nav>
    </div>
    <p v-if="offline || interrupted" class="notice" role="status">
      Connection lost. Stay here until you reconnect.
    </p>
    <dialog ref="dialog" :class="{ resting }" aria-labelledby="support-title" @cancel.prevent="closePanel">
      <template v-if="resting">
        <Picture name="Break" class="rest-picture" />
        <h2 id="support-title">Take a break</h2>
        <p role="status">{{ seconds ? "Your place is saved." : "Come back when you’re ready." }}</p>
        <div class="clock" :style="{ '--left': seconds * 6 + 'deg' }">
          <b role="timer">{{ seconds }} s</b>
        </div>
        <button @click="closePanel()">I'm ready</button>
      </template>
      <template v-else>
        <h2 id="support-title">I want to say…</h2>
        <p class="phrase" role="status" aria-atomic="true">{{ message || "Choose a picture." }}</p>
        <div class="choices">
          <button v-for="[label, phrase] in choices" :key="label" :class="{ selected: message === phrase }"
            @click="label === 'Break' ? startBreak() : say(phrase)">
            <Picture :name="label" />{{ label }}
          </button>
        </div>
        <button @click="closePanel()">Back</button>
      </template>
    </dialog>
  </div>
</template>


<style scoped>
.support { --paper:white; --text:#123f39; --fill:#eff7f3; --accent:#0b674f; --line:#b4d4c8;
  background:var(--paper); color:var(--text); font-family:Nunito,sans-serif;
  position:sticky; top:0; z-index:20; border-bottom:2px solid var(--line) }
.dark { --paper:#101820; --text:white; --fill:#1c3040; --accent:#ffe379; --line:#dfebf5 }
.tools { display:flex; align-items:center; justify-content:space-between; max-width:1160px; margin:auto; padding:.5em 1em; gap:1em }
.brand { white-space:nowrap; font-size:clamp(24px,2.2vw,32px) }
.support a.brand-home { background:transparent; border:0; min-height:0; padding:4px 6px; border-radius:.6em; font-weight:800; color:var(--text) }
.support a.brand-home:hover { opacity:.85 }
nav,.choices { display:grid; gap:.55em; grid-template-columns:repeat(4,minmax(0,1fr)) }
nav { width:min(100%,34em); font-size:max(1em,18px) }
.support :is(a,button) { display:flex; align-items:center; justify-content:center; gap:.3em;
  font:inherit; font-weight:900; line-height:1.2; min-height:58px; padding:.35em; text-decoration:none;
  cursor:pointer; touch-action:manipulation; background:var(--fill); color:var(--text); border:2px solid var(--line);
  border-radius:.85em; overflow-wrap:anywhere; min-width:0 }
nav svg { width:1.35em; height:1.35em; flex-shrink:0 }
.support :is(a,button):focus-visible { outline:3px solid var(--accent); outline-offset:2px }
.support nav a.router-link-active, .support button.selected { border-color:var(--accent); box-shadow:inset 0 0 0 2px var(--accent) }
.support button[aria-pressed=true], .support button:active, .support dialog > button { background:var(--accent); color:var(--paper); border-color:var(--accent) }
.notice { margin:0; padding:.4em; background:var(--fill); text-align:center; font-weight:800 }
dialog { background:var(--paper); color:var(--text); text-align:center; border:2px solid var(--line); border-radius:1.4em;
  padding:1em; width:min(36em,96vw); max-width:96vw; max-height:94dvh; font:inherit; font-size:max(1em,18px); overscroll-behavior:contain }
dialog::backdrop { background:#092e32b8; backdrop-filter:blur(5px) }
dialog h2 { font:800 1.4em/1.15 Baloo,Nunito,sans-serif; margin-bottom:.45em }
dialog p { margin:0 0 .75em; font-weight:800 }
.phrase { background:var(--fill); padding:.55em; border-radius:.75em; color:var(--accent) }
dialog > button { margin:1em auto 0; width:100% }
.choices { grid-template-columns:repeat(3,minmax(0,1fr)) }
.support .choices button { background:var(--paper); flex-direction:column; padding:.3em .2em }
.choices .picture { width:clamp(88px,17dvh,154px); max-width:95% }
.clock { display:grid; place-items:center; margin:1em auto; width:8em; height:8em; border-radius:50%;
  background:conic-gradient(var(--accent) var(--left),var(--fill) 0) }
.clock b { display:grid; place-items:center; border-radius:50%; width:4em; height:4em; background:var(--paper); font-size:1.5em }
@media(max-width:1080px) { .tools { justify-content:center } .tools .brand { display:none } }
@media(max-width:800px) {
  .tools { padding:.45em }
  .support nav :is(a,button) { flex-direction:column; gap:.15em }
  nav { gap:6px; font-size:min(1em,4.8vw) }
  .choices { grid-template-columns:repeat(2,minmax(0,1fr)) }
  dialog { padding:.65em }
  .choices .picture { width:clamp(60px,10dvh,110px) }
}
@media(max-height:540px) { .support { position:static } .choices { grid-template-columns:repeat(3,minmax(0,1fr)) } }
@media(forced-colors:active) { .support button[aria-pressed=true] { outline:4px double Highlight } }


.support:not(.dark) { box-shadow:0 2px 15px #1e5e4110 }
.support:not(.dark) .tools { padding-block:.7em }
.support:not(.dark) nav a.router-link-active { background:var(--accent); color:white; box-shadow:none }
.support:not(.dark) nav :is(button,a):hover { border-color:var(--accent) }
.support .tools nav :is(a,button) { font-weight:850 }
.support dialog { width:min(39em,95vw); padding:1.25em; box-shadow:0 24px 80px #072f3d44 }
.support dialog.resting { width:min(26em,94vw) }
.rest-picture { display:block; margin:auto; width:min(8em,18dvh) }
.support dialog h2 { margin:0 0 .35em; font-size:1.7em }
.support .phrase { font-size:1.12em; margin:0 0 .7em }
.support .choices { gap:.75em }
.support .choices button { padding:.42em; font-size:1.05em; gap:.24em }
.support:not(.dark) .choices button { background:var(--tile,#f0f7fe); border-color:#c2d7db; border-radius:1.12em }
.choices button:nth-child(1) { --tile:#ffefd9 }
.choices button:nth-child(2) { --tile:#e4f4e9 }
.choices button:nth-child(3) { --tile:#e6efff }
.choices button:nth-child(4) { --tile:#dff5ff }
.choices button:nth-child(5) { --tile:#f1ecff }
.choices button:nth-child(6) { --tile:#edf6dc }
.support .choices button.selected,.support .choices button:hover { border-color:var(--accent); box-shadow:inset 0 0 0 2px var(--accent) }
.choices .picture { width:clamp(75px,15dvh,150px) }
.clock { margin:.85em auto; width:8em; height:8em }
.clock b { font-family:Baloo,Nunito,sans-serif; font-size:1.7em; border:0 }
@media(max-width:800px) {
  .support .tools { padding:.45em }
  .support dialog { padding:.72em }
  .support .choices { gap:.5em }
  .support .choices button { padding:.3em .1em; font-size:max(18px,1em) }
  .support dialog h2 { font-size:1.38em }
  .choices .picture { width:clamp(60px,11dvh,112px) }
  .support dialog > button { margin:.65em 0 0 }
}
@media(max-height:650px) { .rest-picture { display:none } }
@media(max-height:540px) { .support dialog { padding:.6em } .choices .picture { width:62px } }
</style>
