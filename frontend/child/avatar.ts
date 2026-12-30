const AVATAR_ICONS: Record<string, string> = {
  lion: "🦁",
  panda: "🐼",
  fox: "🦊",
  owl: "🦉",
  tiger: "🐯",
  elephant: "🐘",
  bear: "🐻",
  rabbit: "🐰",
  cat: "🐱",
  dog: "🐶",
};

export function avatarIcon(avatarKey: string): string {
  return AVATAR_ICONS[avatarKey.toLowerCase()] ?? "🙂";
}

export function hasPortrait(key?: string) {
  return key !== undefined && ["lion", "panda", "fox"].includes(key);
}
