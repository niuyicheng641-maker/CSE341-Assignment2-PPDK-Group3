<script setup lang="ts">
import { computed } from "vue";
const props = defineProps<{ name: string }>();
// Each local transparent sheet has three columns and two rows.
const sheets = {
  garden: ["book", "count", "trophy", "lion", "panda", "fox"],
  requests: ["Help", "Break", "Repeat", "Water", "Toilet", "All done"],
  lessons: ["shapes", "speak", "wash", "friends", "letters", "flower"],
};
const cell = computed(() => {
  for (const [sheet, names] of Object.entries(sheets)) {
    const index = names.indexOf(props.name);
    if (index >= 0) return { sheet, position: (index % 3) * 50 + "% " + Math.floor(index / 3) * 100 + "%" };
  }
  return { sheet: "lessons", position: "100% 100%" };
});
</script>
<template>
  <span aria-hidden="true" class="picture" :class="'sheet-' + cell.sheet" :style="{ backgroundPosition: cell.position }"></span>
</template>
<style scoped>
.picture { display:inline-block; aspect-ratio:1; flex-shrink:0; background-size:300% 200%; background-repeat:no-repeat; forced-color-adjust:none }
.sheet-garden { background-image:url("./garden.png") }
.sheet-requests { background-image:url("./requests.png") }
.sheet-lessons { background-image:url("./lessons.png") }
</style>
