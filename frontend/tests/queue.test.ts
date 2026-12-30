import { test } from "node:test";
import assert from "node:assert/strict";
import { classifyStatus, drainQueue, sameScope, type QueueEntry, type Delivery } from "../progressPages/offline/queueCore.ts";
import { reportCsv, csvCell } from "../dashboardPages/exportCsv.ts";

const a={teacherId:1,learnerId:1}, b={teacherId:1,learnerId:2};
function row(id:string, scope=a):QueueEntry{
  return {completionId:id,scope,payload:{completion_id:id,learner_id:scope.learnerId,activity_id:"math",category:"mathematics",status:"completed",score:80,duration_seconds:5,completed_at:"2026-12-27T01:00:00Z"},queuedAt:1,blocked:false,error:null};
}
function harness(entries:QueueEntry[], delivery:Delivery, online=true, scope=a) {
  const sends:string[]=[],removed:string[]=[],blocked:string[]=[];
  const run=()=>drainQueue(entries,a,{
    currentScope:()=>scope,online:()=>online,send:async(e)=>{sends.push(e.completionId);return delivery;},
    remove:async(id)=>{removed.push(id);},block:async(e)=>{blocked.push(e.completionId);},
  });
  return {sends,removed,blocked,run};
}
test("offline queue never sends or removes",async()=>{
  const h=harness([row("one")],{kind:"accepted"},false);await h.run();assert.deepEqual(h.sends,[]);assert.deepEqual(h.removed,[]);
});
test("reconnect drains only matching learner and teacher scope",async()=>{
  const h=harness([row("one"),row("other",b),row("teacher-other",{teacherId:2,learnerId:1})],{kind:"accepted"});
  const result=await h.run();assert.deepEqual(h.sends,["one"]);assert.deepEqual(h.removed,["one"]);assert.equal(result.synced,1);
});
test("server errors preserve entire queue for retry",async()=>{
  const h=harness([row("one"),row("two")],classifyStatus(503));await h.run();assert.deepEqual(h.sends,["one"]);assert.deepEqual(h.removed,[]);
});
test("expired authorization retains results",async()=>{
  const h=harness([row("one")],classifyStatus(401));await h.run();assert.deepEqual(h.removed,[]);assert.deepEqual(h.blocked,[]);
});
test("conflict quarantines record without deleting it",async()=>{
  const h=harness([row("one")],classifyStatus(409));await h.run();assert.deepEqual(h.blocked,["one"]);assert.deepEqual(h.removed,[]);
});
test("already blocked record is not resent",async()=>{
  const h=harness([{...row("one"),blocked:true}],{kind:"accepted"});await h.run();assert.deepEqual(h.sends,[]);
});
test("child switch before sync cannot expose other results",async()=>{
  const h=harness([row("one")],{kind:"accepted"},true,b);await h.run();assert.deepEqual(h.sends,[]);
  assert.equal(sameScope(a,b),false);
});
test("unknown redirect is not a valid acknowledgement",()=>assert.equal(classifyStatus(302).kind,"retry"));
test("CSV export escapes spreadsheet formulas and commas",()=>{
  assert.equal(csvCell("=1+1"),"\"'=1+1\"");assert.equal(csvCell('a,b"c'),'"a,b""c"');
});


test("CSV keeps scoped stars, title and badges and distinguishes ungraded practice", async () => {
  const { reportCsv } = await import("../dashboardPages/exportCsv.ts");
  const data = {
    learner: {id: 2, display_name: "Siti"}, summary: {completed: 2, average_score: 67, duration_seconds: 31},
    categories: [], rewards: {available: true, total_points: 2, achievements: ["Number Star"]}
  };
  const csv = reportCsv(data as any, [
    {completion_id: "first", activity_title: "Count together", stars: 2},
    {completion_id: "second", activity_id: "member4-practice-counting"}
  ] as any);
  assert.ok(csv.includes('"2","Number Star"'));
  assert.ok(csv.includes('"Count together","2"'));
  assert.ok(csv.includes('"Count the dots",""'));
});
