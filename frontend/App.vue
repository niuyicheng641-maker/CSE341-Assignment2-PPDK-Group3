<template>
  <div
    class="app-shell"
    :class="{ 'learner-display': preferences, 'high-contrast': preferences?.high_contrast }"
    :style="preferences ? { '--learner-font': `${preferences.font_size / 16}rem` } : undefined"
  >
    <a class="skip-link" href="#main-content" @click.prevent="focusMain">Skip to content</a>
    <header class="app-header">
      <p class="app-title">PPDK Digital Learning Platform</p>
    </header>
    <RouterView v-slot="{ Component }">
      <component :is="Component" id="main-content" tabindex="-1" />
    </RouterView>
  </div>
</template>

<script setup lang="ts">
import { computed, watch } from "vue";
import { RouterView, useRoute } from "vue-router";
import { useLoginStore } from "./loginPages";

const route = useRoute();
const store = useLoginStore();
const preferences = computed(() =>
  store.role === "child" && route.name !== "teacher-login" ? store.preferences : null,
);

function focusMain() {
  document.getElementById("main-content")?.focus();
}

watch(
  () => [route.path, route.name] as const,
  ([path], [previousPath, previousName]) => {
    if (previousName && path !== previousPath) focusMain();
  },
  { flush: "post" },
);
</script>
