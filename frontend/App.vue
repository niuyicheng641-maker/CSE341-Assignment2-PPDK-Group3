<script setup lang="ts">
import { RouterView } from "vue-router";
import "./garden/base.css";
import "./garden/teacher.css";
import { useLoginStore } from "./loginPages";
const store = useLoginStore();
</script>
<template>
  <RouterView v-if="$route.name === 'activities'" />
  <div
    v-else
    class="welcome"
    :class="{ profiles: $route.name === 'avatar-selection' }"
  >
    <div class="welcome-frame">
      <header class="brand">
        <img src="./garden/art/sprout.svg" alt="" />PPDK
        <span>Digital Learning Platform</span>
      </header>
      <div class="welcome-layout">
        <section class="welcome-art">
          <div class="intro">
            <div class="eyebrow">
              {{
                $route.name === "avatar-selection"
                  ? "Our classroom"
                  : "Welcome to"
              }}
            </div>
            <h1>Learning <em>Garden</em></h1>
            <p>
              {{
                $route.name === "avatar-selection"
                  ? store.role === "child"
                    ? "Your next activity is ready."
                    : "Pick a learner to begin."
                  : "A place to play, practise and grow."
              }}
            </p>
          </div>
          <img src="./garden/art/meadow.svg" alt="" />
        </section>
        <RouterView />
      </div>
    </div>
  </div>
</template>
