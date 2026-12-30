import '../loginPages/styles.css'
import {createApp} from 'vue'
import {createMemoryHistory,createRouter} from 'vue-router'
import App from '../App.vue'
import Welcome from './Welcome.vue'
import Activities from '../activityPages/Activities.vue'
const router=createRouter({history:createMemoryHistory(),routes:[{path:'/',alias:'/avatars',component:Welcome},{path:'/activities',name:'activities',component:Activities}]})
createApp(App).use(router).mount('#app')
