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
      <Picture name="flower" />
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
.child-home { max-width: 1060px; font-size:inherit; margin: auto; font-family: Nunito, sans-serif; font-weight: 700 }
.hello { display:flex; justify-content:space-between; align-items:center; background:linear-gradient(116deg,#e1f5eb,#c7edfc);
  color:#123f39; border-radius:1.5em; overflow:hidden; margin-bottom:1em }
.hello div { padding:1.25em 0 1.25em 1.5em; z-index:1 }
.hello .picture { width:clamp(100px,14vw,150px); margin-right:6% }
h1 { font:800 clamp(1.6em,4vw,2.35em)/1.1 Baloo,Nunito,sans-serif; margin:0 0 .15em; outline:none }
p { margin:0 }
nav { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:1em }
nav a { display:flex; align-items:center; gap:.8em; padding:.7em 1em .7em .7em;
  color:var(--ink); text-decoration:none; background:var(--surface); border:2px solid var(--border);
  box-shadow:0 5px var(--border); border-radius:1.3em; min-width:0; touch-action:manipulation }
nav strong { font:800 max(1.18em,22px)/1.2 Baloo,Nunito,sans-serif; overflow-wrap:anywhere }
nav svg { margin-left:auto; flex-shrink:0 }
.art { display:grid; place-items:center; flex:0 0 30%; aspect-ratio:1; border-radius:1em; background:var(--wash) }
.art > span:not(.picture) { font-size:clamp(3rem,6vw,5rem); line-height:1 }
.art .picture { width:94%; max-width:155px; justify-self:center }
nav a:hover { border-color:var(--accent) }
nav a:active { transform:translateY(3px) }
.high-contrast .hello { background:var(--tint); color:white; border:2px solid white }
.high-contrast .hello .picture { display:none }
.high-contrast .hello div { padding:1em; margin:auto; text-align:center }
.high-contrast nav a { box-shadow:none; border-color:white }
.high-contrast nav svg { color:var(--accent) }
footer { display:flex; flex-wrap:wrap; align-items:start; justify-content:center; text-align:center; gap:.6em; margin-top:1em; font-size:max(16px,.82em) }
summary, details a, button { color:var(--muted); cursor:pointer; min-height:48px; padding:.6em; font:inherit }
details a { display:inline-block }
button { margin:auto; background:var(--surface); border:1px solid var(--control-border); border-radius:1em; display:flex; gap:.5em; align-items:center }
:is(a,button,summary):focus-visible { outline:4px solid var(--focus); outline-offset:3px }
@media(max-width:800px) {
  .hello div { padding:1em }
  .hello .picture { margin-right:3% }
  nav { gap:.65em }
  nav a { flex-direction:column; padding:.55em; gap:.5em; text-align:center }
  nav strong { font-size:max(1em,18px) }
  nav svg { display:none }
  .art { width:100%; flex:auto; height:clamp(100px,29vw,150px); aspect-ratio:auto; grid-template-rows:100% }
  .art .picture { width:auto; height:96% }
  footer { justify-content:center; text-align:center }
}
@media(max-width:460px) { .hello .picture { display:none } .hello div { text-align:center; width:100% } }
</style>
