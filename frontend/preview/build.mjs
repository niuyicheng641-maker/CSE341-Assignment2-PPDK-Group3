import {build} from 'vite'
import vue from '@vitejs/plugin-vue'
import fs from 'node:fs'
// Isolate the in-memory preview from the production module and its authenticated API.
const offline={
  name:'preview-only',
  enforce:'pre',
  transform(source,id) {
    if(id.endsWith('/activityPages/Activities.vue'))
      return source.replace('from "../loginPages"','from "../preview/profile"').replace('from "./client"','from "../preview/practice"')
        .replace('aria-label="Profile"','aria-label="Preview profiles"')
    if(id.endsWith('/App.vue')) return source.replace('from "./loginPages"','from "./preview/profile"')
    if(id.endsWith('/rewardPages/Result.vue'))return source.replace('Stars saved','Preview stars')
  }
}
const [out]=await build({configFile:false,plugins:[offline,vue()],define:{'process.env.NODE_ENV':'"production"'},build:{write:false,lib:{entry:'preview/main.ts',formats:['iife'],name:'Preview'}}})
const js=out.output.find(x=>x.type==='chunk').code
const css=out.output.find(x=>x.fileName.endsWith('.css')).source
const notices=['garden/nunito-LICENSE.txt','garden/baloo-2-LICENSE.txt','node_modules/vue/LICENSE','node_modules/vue-router/LICENSE'].map(x=>fs.readFileSync(x,'utf8')).join('\n')
fs.writeFileSync('PPDK-Garden-Preview.html','<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PPDK Learning Garden · Offline preview</title><style>'+css+'</style><div id="app"></div><script>'+js.replaceAll('</script','<\\/script')+'</script><pre hidden>'+notices.replaceAll('&','&amp;').replaceAll('<','&lt;')+'</pre></html>')
