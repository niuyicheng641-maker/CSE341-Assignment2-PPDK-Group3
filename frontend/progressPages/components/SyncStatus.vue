<template>
  <section class="m4-sync" role="status" aria-live="polite">
    <span class="m4-dot" :class="online ? 'online' : 'offline'" aria-hidden="true"></span>
    <div>
      <strong>{{ online ? (syncing ? 'Synchronizing…' : 'Online') : 'Offline — results save on this device' }}</strong>
      <div>{{ pending }} pending · {{ blocked }} require review</div>
      <small v-if="lastMessage">{{ lastMessage }}</small>
      <small v-else-if="lastSynchronized">Last synchronized: {{ new Date(lastSynchronized).toLocaleTimeString() }}</small>
    </div>
    <button v-if="online && pending" type="button" class="m4-btn secondary" :disabled="syncing" @click="syncPending">Retry sync</button>
  </section>
</template>
<script setup lang="ts">
import { useProgressSync } from "../offline/sync";
const {online, pending, blocked, syncing, lastMessage, lastSynchronized, syncPending} = useProgressSync();
</script>
