import {reactive} from 'vue'
const profile=reactive({role:'child',accessToken:'preview',activeLearner:{id:1,display_name:'Aiman'},preferences:{font_size:20,high_contrast:false,speech_enabled:true,speech_rate:4},clearSession(){}})
export function useLoginStore(){return profile}
