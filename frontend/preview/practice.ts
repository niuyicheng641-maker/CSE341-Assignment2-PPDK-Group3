import data from '../../database/seed/activities.json'
import type {Submission} from '../activityPages/client'
export type {Exercise,Receipt} from '../activityPages/client'
export {newId} from '../activityPages/client'
import {useLoginStore} from './profile'
const activities=data.map(x=>({...x.fields,code:x.pk}))
const accounts=new Map<number,{balance:number,completed:Set<string>}>()
export async function request<T>(path:string,token:string,body?:Submission):Promise<T>{
 const id=useLoginStore().activeLearner.id
 if(!accounts.has(id))accounts.set(id,{balance:0,completed:new Set()})
 const a=accounts.get(id)!
 if(!body)return {activities,stars:a.balance,completed:[...a.completed]} as T
 const score=body.answers.filter(x=>x.length===1).length,total=body.answers.length
 const stars=1+Number(score*2>=total)+Number(score===total)
 a.balance+=stars
 a.completed.add(body.activity_id)
 return {...body,stars,balance:a.balance,total,score} as T
}
const memory=new Map<string,Submission>()
export function queue(x:Submission){memory.set(x.attempt_id,x);return true}
export function pending(id:number){return [...memory.values()].filter(x=>x.learner_id===id)}
export function acknowledge(id:string){memory.delete(id)}
