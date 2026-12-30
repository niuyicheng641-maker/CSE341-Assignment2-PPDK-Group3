import badgeNames from "../../database/garden_badges.json";
import type { Exercise } from "../activityPages/client";
export function group(code: string) {
  return code.replace(/-l[23]$/, "");
}
export function difficulty(code: string) {
  return Number(code.match(/-l([23])$/)?.[1] || 1);
}
export function tile(code: string) {
  return Number(group(code).split("-")[0]) || 0;
}
export function badge(ex: Exercise) {
  return (badgeNames as Record<string, string>)[group(ex.code)] || ex.title;
}

export const lessonArt = ["flower", "book", "count", "shapes", "speak", "wash", "friends", "letters"];
export function badgePicture(name: string) {
  const code = Object.entries(badgeNames).find(([, label]) => label === name)?.[0];
  return code ? lessonArt[tile(code)] || "trophy" : "trophy";
}
