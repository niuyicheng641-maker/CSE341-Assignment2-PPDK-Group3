<script setup lang="ts">
import { useLoginStore } from "../loginPages";
import { image } from "../garden/collection";
import { useRouter } from "vue-router";
const store = useLoginStore();
const router = useRouter();
function leave() {
  store.clearSession();
  void router.replace("/login");
}
const cards = [
  ["/activities", "Play & learn", "01"],
  ["/activities/counting", "Count the dots", "02"],
  ["/progress/me", "My progress", "03"],
  ["/avatars", "My picture", "06"],
];
</script>

<template>
  <main class="child-home">
    <h1 tabindex="-1">Hello, {{ store.activeLearner?.display_name }}!</h1>
    <p>What would you like to do?</p>
    <nav aria-label="My garden">
      <RouterLink v-for="[path, label, art] in cards" :key="path" :to="path">
        <img :src="image(art)" alt="" />{{ label }}
      </RouterLink>
    </nav>
    <details>
      <summary>Display preferences and testing</summary>
      <p>Text size {{ store.preferences?.font_size }} px · High contrast {{ store.preferences?.high_contrast ? 'on' : 'off' }}</p>
      <RouterLink to="/progress/demo">Offline progress demo</RouterLink>
    </details>
    <button class="teacher" @click="leave">Teacher sign in</button>
  </main>
</template>

<style scoped>
details { margin-top: 1.4em }
summary, details a, .teacher { color:var(--ink); cursor:pointer; min-height:48px; padding:.6em; font-size:max(16px,.8em) }
details a { display:inline-block }
.teacher { background:var(--surface); border:2px solid var(--control-border); border-radius:.65em }
.child-home { max-width: 44em; margin: auto; text-align: center; font-family: Nunito, sans-serif }
nav { display:grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap:clamp(.5em,2vw,1em); margin-top:1.5em }
nav a { display:grid; justify-items:center; align-content:center; padding:.8em .3em; font-weight:900;
  color:var(--ink); background:var(--surface); border:2px solid var(--control-border);
  box-shadow:0 5px var(--control-border); border-radius:1.25em; text-decoration:none; overflow-wrap:anywhere }
nav a:hover { background:var(--tint) }
nav a:active { transform:translateY(3px) }
nav img { width:min(100%, 8em); height:clamp(4rem,16vw,8rem); object-fit:contain; margin-bottom:.4em }
nav a:focus-visible { outline:4px solid var(--focus); outline-offset:4px }
</style>
