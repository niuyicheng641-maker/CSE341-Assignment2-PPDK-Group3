import type { Exercise } from "../activityPages/client";
const art = import.meta.glob("./art/*.svg", {
  eager: true,
  import: "default",
}) as Record<string, string>;
export const badgeNames = [
  "Story Scout",
  "Number Star",
  "Pattern Pro",
  "Word Wizard",
  "Helping Hands",
  "Kind Friend",
  "Letter Hero",
];
export function group(code: string) {
  return code.replace(/-l[23]$/, "");
}
export function difficulty(code: string) {
  return Number(code.match(/-l([23])$/)?.[1] || 1);
}
export function tile(code: string) {
  return Number(group(code).split("-")[0]) || 0;
}
export function image(code: string) {
  return art["./art/" + tile(code) + ".svg"] ?? art["./art/sprout.svg"];
}
export function badge(ex: Exercise) {
  return badgeNames[tile(ex.code) - 1] || ex.title;
}
