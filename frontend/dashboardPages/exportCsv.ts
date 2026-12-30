import type { LearnerReport, ProgressRecord } from "../progressPages/types";

/** Prevent spreadsheet formula interpretation of user-provided strings. */
export function csvCell(value: unknown): string {
  let text = value === null || value === undefined ? "" : String(value);
  if (/^[\s]*[=+\-@]/.test(text) || /^[\t\r\n]/.test(text)) text = "'" + text;
  return '"' + text.replace(/"/g, '""') + '"';
}
export function reportCsv(report: LearnerReport, records: ProgressRecord[]): string {
  const rows: unknown[][] = [
    ["Learner ID","Learner", "Completed attempts","Average score (%)","Learning duration (seconds)","Garden stars","Badges"],
    [report.learner.id,report.learner.display_name,report.summary.completed,report.summary.average_score,report.summary.duration_seconds,report.rewards?.available?report.rewards.total_points:"Unavailable",report.rewards?.achievements.join(", ")],
    [], ["Category","Completed","Average score (%)","Duration (seconds)"],
    ...report.categories.map(c => [c.label,c.completed,c.average_score,c.duration_seconds]),
    [], ["Completion ID","Activity ID","Category","Status","Score (%)","Duration (seconds)","Completed at","Received at","Activity title","Garden stars"],
    ...records.map(r=>[r.completion_id,r.activity_id,r.category,r.status,r.score,r.duration_seconds,r.completed_at,r.received_at,r.activity_title ?? (r.activity_id==="member4-practice-counting"?"Count the dots":""),r.stars]),
  ];
  return "\uFEFF"+rows.map(row=>row.map(csvCell).join(",")).join("\r\n");
}
export function downloadCsv(report:LearnerReport,records:ProgressRecord[]):void{
  const url=URL.createObjectURL(new Blob([reportCsv(report,records)],{type:"text/csv;charset=utf-8"}));
  const anchor=document.createElement("a");anchor.href=url;anchor.download=`learner-${report.learner.id}-report.csv`;anchor.click();
  window.setTimeout(()=>URL.revokeObjectURL(url),1000);
}
