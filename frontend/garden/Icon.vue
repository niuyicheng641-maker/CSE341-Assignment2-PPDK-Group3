<script setup lang="ts">
const paths = {
  sound: "M11 4 5 9H2v6h3l6 5z M15 8q4 4 0 8 M18 5q7 7 0 14",
  mute: "M11 4 5 9H2v6h3l6 5z M16 9l6 6m0-6-6 6",
  contrast: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M12 2v20",
  back: "M20 12H4M11 5l-7 7 7 7",
  go: "M4 12h16M13 5l7 7-7 7",
  check: "M4 12l5 5L20 6",
  person: "M16 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21a8 6 0 0 1 16 0",
  medal:
    "M19 9a7 7 0 1 1-14 0 7 7 0 1 1 14 0 M7 14l-1 8 6-3 6 3-1-8 M10 9l1.5 1.5L14 8",
  pause: "M8 5v14M16 5v14",
  play: "M6 4v16l13-8z",
};
defineProps<{ name: keyof typeof paths }>();
</script>
<template>
  <svg
    width="24"
    height="24"
    viewBox="0 0 24 24"
    aria-hidden="true"
    fill="none"
    stroke="currentColor"
    stroke-width="2.3"
    stroke-linecap="round"
    stroke-linejoin="round"
  >
    <path :d="paths[name]" />
    <path
      v-if="name === 'contrast'"
      fill="currentColor"
      d="M12 2a10 10 0 0 1 0 20Z"
    />
  </svg>
</template>
