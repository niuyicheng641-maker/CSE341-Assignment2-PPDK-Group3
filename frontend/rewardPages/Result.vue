<script setup lang="ts">
import Icon from "../garden/Icon.vue";
import Picture from "../child/Picture.vue";
defineProps<{
  stars: number;
  score: number;
  total: number;
  saved: boolean;
  badge: string;
  picture: string;
}>();
defineEmits(["again", "home", "badges"]);
</script>
<template>
  <section class="finish">
    <div class="stars" role="img" :aria-label="stars + ' stars'">
      <img
        v-for="n in stars"
        :key="n"
        :style="{ animationDelay: (n - 1) * 120 + 'ms' }"
        src="../garden/art/star.svg"
        alt=""
      />
    </div>
    <h1>Well done!</h1>
    <p>You finished all {{ total }} steps.</p>
    <p>
      {{ score }} correct on the first try ·
      <span role="status">{{ saved ? "Stars saved" : "Stars pending" }}</span>
    </p>
    <button v-if="badge" class="new-badge" @click="$emit('badges')">
      <Picture :name="picture" class="reward-art" /><span
        ><small>New badge</small>{{ badge }}</span
      ><Icon name="go" />
    </button>
    <div class="row">
      <button @click="$emit('again')">Play again</button
      ><button class="primary" @click="$emit('home')">
        All activities <Icon name="go" />
      </button>
    </div>
  </section>
</template>
