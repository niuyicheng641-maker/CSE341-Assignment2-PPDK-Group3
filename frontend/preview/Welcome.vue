<script setup lang="ts">
import {useLoginStore} from './profile'
import {useRouter} from 'vue-router'
const router=useRouter()
function enter(name:string,id:number){
 const store=useLoginStore()
 store.activeLearner={id,display_name:name}
 store.preferences.high_contrast=id===2
 store.preferences.speech_enabled=id!==3
 router.push('/activities')
}
</script>
<template>
<main class="page-card">
<div class="eyebrow" style="color:#17674e;margin-bottom:18px">Offline preview</div>
<h1>Choose a learner</h1>
<p class="hint">Try all 21 activities. Stars and badges last until you refresh this page.</p>
<div style="display:grid;gap:16px;margin-top:28px">
<button class="button" @click="enter('Aiman',1)">Aiman · Start learning →</button>
<button class="button button-secondary" @click="enter('Siti',2)">Siti · High contrast</button>
<button class="button button-secondary" @click="enter('Mei Ling',3)">Mei Ling · Quiet mode</button>
</div>
</main>
</template>
