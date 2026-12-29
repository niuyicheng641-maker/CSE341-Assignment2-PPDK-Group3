export interface Exercise {
  code: string;
  title: string;
  category: string;
  icon: string;
  steps: {
    prompt: string;
    picture: string;
    choices: { icon: string; label: string }[];
    correct: number;
  }[];
}
export interface Submission {
  learner_id: number;
  attempt_id: string;
  activity_id: string;
  duration_seconds?: number;
  answers: number[][];
}
export interface Receipt extends Omit<Submission, "answers"> {
  category: string;
  score: number;
  total: number;
  steps_completed: number;
  status: "completed";
  balance: number;
  stars: number;
  completed_at: string;
  created: boolean;
}
export function newId() {
  const b = crypto.getRandomValues(new Uint8Array(16));
  b[6] = (b[6] & 15) | 64;
  b[8] = (b[8] & 63) | 128;
  return Array.from(
    b,
    (x, i) =>
      ([4, 6, 8, 10].includes(i) ? "-" : "") + x.toString(16).padStart(2, "0"),
  ).join("");
}
export async function request<T>(
  path: string,
  token: string,
  body?: Submission,
): Promise<T> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 8000);
  try {
    const res = await fetch("/api/activities" + path, {
      method: body ? "POST" : "GET",
      signal: controller.signal,
      cache: "no-store",
      headers: {
        Authorization: "Bearer " + token,
        "Content-Type": "application/json",
      },
      body: JSON.stringify(body),
    });
    if (!res.ok) throw new Error(String(res.status));
    return await res.json();
  } finally {
    clearTimeout(timeout);
  }
}
// Store each pending completion separately so other tabs cannot overwrite it.
const prefix = "ppdk.activity.pending.v1.";
const memory = new Map<string, Submission>();
export function queue(data: Submission) {
  memory.set(data.attempt_id, data);
  try {
    localStorage.setItem(prefix + data.attempt_id, JSON.stringify(data));
    return true;
  } catch {
    return false;
  }
}
export function pending(id: number) {
  try {
    for (const k of Object.keys(localStorage).filter((k) =>
      k.startsWith(prefix),
    )) {
      const item = JSON.parse(localStorage.getItem(k)!);
      if (item?.learner_id === id && k === prefix + item.attempt_id)
        memory.set(item.attempt_id, item);
    }
  } catch {
    /* use memory until storage becomes available */
  }
  return [...memory.values()].filter((x) => x.learner_id === id);
}
export function acknowledge(key: string) {
  memory.delete(key);
  try {
    localStorage.removeItem(prefix + key);
  } catch {
    /* server also deduplicates */
  }
}
