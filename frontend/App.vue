<template>
  <a class="skip-link" href="#main-content" @click.prevent="focusMain">Skip to content</a>
  <Support v-if="preferences" :key="store.activeLearner?.id" />
  <RouterView v-if="route.name === 'activities'" />
  <div v-else-if="['teacher-login','avatar-selection'].includes(String(route.name))" class="welcome" :class="{profiles: route.name === 'avatar-selection'}">
    <div class="welcome-frame">
      <header class="brand"><img src="./garden/art/sprout.svg" alt="">PPDK <span>Digital Learning Platform</span></header>
      <div class="welcome-layout">
        <section class="welcome-art" aria-hidden="true">
          <div class="intro"><div class="eyebrow">Welcome to</div><h1>Learning <em>Garden</em></h1></div>
          <img src="./child/welcome.png" alt="">
        </section>
        <RouterView v-slot="{ Component }"><component :is="Component" id="main-content" tabindex="-1" /></RouterView>
      </div>
    </div>
  </div>
  <div v-else
    class="app-shell"
    :class="{ 'learner-display': preferences, 'high-contrast': preferences?.high_contrast }"
    :style="preferences ? { '--learner-font': `${preferences.font_size / 16}rem` } : undefined"
  >
    <header v-if="!preferences" class="app-header">
      <p class="app-title"><img src="./garden/art/sprout.svg" alt="">Learning Garden</p>
      <span class="app-caption">Teacher workspace</span>
    </header>
    <RouterView v-slot="{ Component }">
      <component :is="Component" id="main-content" tabindex="-1" />
    </RouterView>
  </div>
</template>

<script setup lang="ts">
import Support from "./child/Support.vue";
import "./garden/base.css";
import "./garden/teacher.css";
import { computed, watch } from "vue";
import { RouterView, useRoute } from "vue-router";
import { useLoginStore } from "./loginPages";

const route = useRoute();
const store = useLoginStore();
const preferences = computed(() =>
  store.role === "child" && (route.meta.requiredRole === "child" || route.name === "avatar-selection") ? store.preferences : null,
);

function focusMain() {
  const main = document.getElementById("main-content") ?? document.querySelector<HTMLElement>("main.garden");
  if (main) { main.tabIndex = -1; main.focus({ preventScroll: true }); }
}

watch(
  () => [route.path, route.name] as const,
  ([path], [previousPath, previousName]) => {
    if (previousName && path !== previousPath) {
      window.scrollTo(0, 0);
      if (path === "/home") document.querySelector<HTMLElement>(".child-home h1")?.focus({ preventScroll: true });
      else focusMain();
    }
  },
  { flush: "post" },
);
</script>
