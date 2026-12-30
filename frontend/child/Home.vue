<script setup lang="ts">
import { useRouter } from "vue-router";
import { useLoginStore } from "../loginPages";
import Picture from "./Picture.vue";
import Icon from "../garden/Icon.vue";
import { avatarIcon, hasPortrait } from "./avatar";

const store = useLoginStore();
const router = useRouter();
const cards = [
  { path: "/activities", label: "Play & learn", picture: "book", color: "#dcf2e3" },
  { path: "/activities/counting", label: "Count the dots", picture: "count", color: "#ffeabf" },
  { path: "/progress/me", label: "My progress", picture: "trophy", color: "#e5e3fc" },
  { path: "/avatars", label: "My picture", picture: "", color: "#d9eef9" },
];
function leave() {
  store.clearSession();
  void router.replace("/login");
}
</script>

<template>
  <main class="child-home">
    <section class="hello">
      <div>
        <h1 tabindex="-1">Hello, {{ store.activeLearner?.display_name }}!</h1>
        <p>What would you like to do?</p>
      </div>
      <div class="meadow" aria-hidden="true">
        <span class="cloud"></span><span class="hill"></span>
        <Picture name="flower" />
      </div>
    </section>
    <nav aria-label="My garden">
      <RouterLink v-for="card in cards" :key="card.path" :to="card.path" :style="{ '--wash': card.color }">
        <span class="art" aria-hidden="true">
          <Picture v-if="card.picture" :name="card.picture" />
          <Picture v-else-if="hasPortrait(store.activeLearner?.avatar_key)" :name="store.activeLearner!.avatar_key" />
          <span v-else>{{ avatarIcon(store.activeLearner?.avatar_key ?? "") }}</span>
        </span>
        <strong>{{ card.label }}</strong>
        <Icon name="go" />
      </RouterLink>
    </nav>
    <footer>
      <details>
        <summary>Teacher tools</summary>
        <p>Text size {{ store.preferences?.font_size }} px · High contrast {{ store.preferences?.high_contrast ? 'on' : 'off' }}</p>
        <RouterLink to="/progress/demo">Offline progress demo</RouterLink>
        <button @click="leave"><Icon name="person" />Teacher sign in</button>
      </details>
    </footer>
  </main>
</template>

<style scoped>
.child-home { max-width:1040px; margin:0 auto; font:700 1em/1.35 Nunito,system-ui,sans-serif }
.hello {
  position:relative; display:flex; justify-content:space-between; align-items:center;
  border-radius:1.6em; overflow:hidden; min-height:clamp(144px,16vw,190px);
  background:linear-gradient(108deg,#def6ea 12%,#bfeafa 65%,#a4ddf9); color:#113f37;
  margin-bottom:clamp(16px,2.4vw,26px);
}
.hello > div:first-child { padding:1.3em 1em 1.3em 2em; z-index:1; max-width:71% }
h1 { font:800 clamp(1.85em,4.2vw,3em)/1.04 Baloo,Nunito,sans-serif; letter-spacing:-.025em; margin:0 0 .13em; outline:none }
p { margin:0; font-size:max(1.08em,18px) }
.meadow { position:absolute; right:0; width:40%; height:100%; overflow:hidden;
  mask-image:linear-gradient(90deg,transparent,#000 23%) }
.meadow .picture { position:absolute; bottom:3%; right:16%; width:min(17vw,173px); max-height:96%; height:auto }
.cloud,.cloud::before,.cloud::after { position:absolute; border-radius:100px; background:white }
.cloud { width:24%; height:10%; left:20%; top:26%; opacity:.92 }
.cloud::before,.cloud::after { content:""; bottom:0; width:48%; aspect-ratio:1; left:15% }
.cloud::after { left:51%; width:34% }
.hill,.hill::after { position:absolute; bottom:-46%; width:91%; right:-34%; height:92%; background:#96d3a1; border-radius:50% }
.hill::after { content:""; width:131%; height:86%; right:42%; bottom:-8%; background:#c5e6a0 }
nav { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:clamp(14px,2vw,22px) }
nav a { display:flex; align-items:center; gap:clamp(12px,2.3vw,25px); padding:.8em 1.3em .8em .8em;
  color:var(--ink); text-decoration:none; background:var(--surface); border:2px solid var(--border);
  box-shadow:0 4px 0 #dae7dc,0 9px 22px #193b2810; border-radius:1.55em; min-width:0; touch-action:manipulation }
nav strong { font:800 clamp(max(1.15em,22px),2.35vw,max(1.38em,28px))/1.1 Baloo,Nunito,sans-serif;
  letter-spacing:-.014em; overflow-wrap:anywhere }
nav svg { color:var(--accent); margin-left:auto; width:1.7em; height:1.7em; flex-shrink:0 }
.art { display:grid; place-items:center; flex:0 0 33%; aspect-ratio:1; border-radius:1.12em; background:var(--wash) }
.art > span:not(.picture) { font-size:clamp(3rem,6vw,5rem); line-height:1 }
.art .picture { width:94%; max-width:155px }
nav a:hover { border-color:var(--accent); box-shadow:0 4px 0 var(--border) }
nav a:active { transform:translateY(2px) }
.high-contrast .hello { background:var(--tint); color:white; border:2px solid white }
.high-contrast .meadow { display:none }
.high-contrast .hello > div:first-child { max-width:100%; padding:1em; margin:auto; text-align:center }
.high-contrast nav a { box-shadow:none; border-color:white }
footer { text-align:center; display:flex; justify-content:center; margin-top:1.25em; font-size:max(16px,.86em) }
summary, details a, button { color:var(--muted); cursor:pointer; min-height:48px; padding:.65em; font:inherit }
summary { font-weight:800 }
details a { display:inline-block }
button { margin:auto; background:var(--surface); border:1px solid var(--control-border); border-radius:1em; display:flex; gap:.5em; align-items:center }
:is(a,button,summary):focus-visible { outline:4px solid var(--focus); outline-offset:3px }
@media(max-width:880px) {
  .hello { min-height:122px }
  .hello > div:first-child { padding:1.1em }
  .meadow .picture { right:12%; width:min(22vw,128px) }
  nav a { padding:.7em; gap:.75em }
  nav strong { font-size:max(1.08em,20px) }
  nav svg { display:none }
}
@media(max-width:630px) {
  .hello { min-height:100px; border-radius:1.1em }
  .hello > div:first-child { padding:.87em; max-width:78% }
  .hello p { font-size:1em; line-height:1.25 }
  .hello .cloud { display:none }
  .meadow .picture { right:4%; width:24vw }
  h1 { font-size:1.55em }
  nav { gap:14px 10px }
  nav a { flex-direction:column; padding:.45em .45em .65em; gap:.55em; text-align:center; border-radius:1.05em }
  nav strong { font-size:max(1em,18px) }
  .art { width:100%; flex:none; height:clamp(96px,32vw,166px); aspect-ratio:auto; grid-template-rows:100%; border-radius:.8em }
  .art .picture { width:auto; height:96%; max-width:100% }
}
@media(max-width:350px) {
  .hello > div:first-child { max-width:100% }
  .meadow { display:none }
  nav strong { font-size:max(.94em,17px) }
}
</style>
