import { computed, ref, watch } from "vue";
import { useLoginStore } from "../../loginPages";
import type { ActivityResult, CompletionPayload, ProgressScope, CompletionResponse } from "../types";
import { CATEGORIES } from "../types";
import { blockCompletion, listCompletions, putCompletion, removeCompletion } from "./storage";
import { classifyStatus, drainQueue, sameScope, type Delivery, type QueueEntry } from "./queueCore";

const online = ref(navigator.onLine);
const pending = ref(0);
const blocked = ref(0);
const syncing = ref(false);
const lastMessage = ref("");
const lastSynchronized = ref<string | null>(null);
let initialized = false;
let running: Promise<void> | null = null;

export function getProgressScope(): ProgressScope | null {
  const store = useLoginStore();
  if (!store.isAuthenticated || store.role !== "child" || !store.hasActiveClassroomSession ||
      !store.teacher || !store.activeLearner) return null;
  return { teacherId: store.teacher.id, learnerId: store.activeLearner.id };
}

export function newCompletionId(): string {
  return crypto.randomUUID(); // localhost or HTTPS
}

/** Called by Member 1 when an already-loaded activity finishes.
 * Capture scope + completion ID when the attempt starts. Reuse the same ID and
 * exact result for a retry. Never pass another learner's result.
 */
export async function submitActivityCompletion(result: ActivityResult, scope: ProgressScope): Promise<void> {
  if (!sameScope(getProgressScope(), scope)) throw new Error("The active learner has changed.");
  const id = result.completion_id;
  if (!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(id)) throw new Error("A stable UUID completion ID is required.");
  const activityId = String(result.activity_id).trim();
  if (!activityId || activityId.length > 80 || !CATEGORIES.some(c => c.key === result.category) ||
      !Number.isInteger(result.score) || result.score < 0 || result.score > 100 ||
      !Number.isInteger(result.duration_seconds) || result.duration_seconds < 0 || result.duration_seconds > 86400 ||
      !Number.isFinite(Date.parse(result.completed_at))) throw new Error("Invalid activity result.");
  const payload: CompletionPayload = {
    completion_id: id.toLowerCase(), learner_id: scope.learnerId,
    activity_id: activityId, category: result.category, status: "completed",
    score: result.score, duration_seconds: result.duration_seconds,
    completed_at: new Date(result.completed_at).toISOString(),
  };
  // Durability first, even when online. A lost acknowledgement cannot lose
  // the attempt; the server will accept the same UUID again without duplication.
  await putCompletion({ completionId: payload.completion_id, scope: {...scope}, payload, queuedAt: Date.now(), blocked: false, error: null });
  await refreshQueue();
  void syncPending();
}

export async function refreshQueue(): Promise<void> {
  const scope = getProgressScope();
  if (!scope) { pending.value = 0; blocked.value = 0; return; }
  try {
    const entries = await listCompletions(scope);
    if (sameScope(getProgressScope(), scope)) {
      pending.value = entries.filter(e => !e.blocked).length;
      blocked.value = entries.filter(e => e.blocked).length;
    }
  } catch {
    if (sameScope(getProgressScope(), scope)) lastMessage.value = "Local storage unavailable. Do not close the activity before saving.";
  }
}

async function send(entry: QueueEntry): Promise<Delivery> {
  const store = useLoginStore();
  if (!sameScope(getProgressScope(), entry.scope) || !store.accessToken)
    return { kind: "reauth", message: "Re-authenticate the same learner." };
  // Pin the credential to the scope used above. No credential is persisted in IndexedDB.
  const token = store.accessToken;
  const response = await fetch("/api/progress", {
    method: "POST",
    headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json", Accept: "application/json" },
    body: JSON.stringify(entry.payload), signal: AbortSignal.timeout(15000), cache: "no-store",
  });
  const decision = classifyStatus(response.status);
  if (decision.kind === "accepted") {
    const data = await response.json() as CompletionResponse;
    if (data.record?.completion_id !== entry.payload.completion_id ||
        data.record?.learner_id !== entry.scope.learnerId ||
        typeof data.created !== "boolean") return { kind: "retry", message: "Invalid acknowledgement; result retained." };
  }
  if (decision.kind === "reauth" && store.accessToken === token) {
    store.clearSession();
    // Match Member 3's 401/403 treatment. The queue survives navigation; only
    // a newly authorized session for this exact teacher+learner can resume it.
    window.location.assign(`${import.meta.env.BASE_URL}login?reason=${response.status === 401 ? "session_expired" : "not_authorized"}`);
  }
  return decision;
}

export function syncPending(): Promise<void> {
  if (running) return running;
  const scope = getProgressScope();
  if (!scope || !navigator.onLine) return Promise.resolve();
  syncing.value = true;
  running = (async () => {
    try {
      const result = await drainQueue(await listCompletions(scope), scope, {
        currentScope: getProgressScope, online: () => navigator.onLine, send,
        remove: removeCompletion, block: blockCompletion,
      });
      if (sameScope(getProgressScope(), scope)) {
        lastMessage.value = result.message;
        if (result.synced) lastSynchronized.value = new Date().toISOString();
      }
    } catch {
      if (sameScope(getProgressScope(), scope)) lastMessage.value = "Synchronization interrupted. Saved records retained.";
    } finally {
      syncing.value = false;
      running = null;
      await refreshQueue();
    }
  })();
  return running;
}

export function initializeProgressSync(): void {
  if (initialized) return;
  initialized = true;
  window.addEventListener("online", () => { online.value = true; void syncPending(); });
  window.addEventListener("offline", () => { online.value = false; });
  // A new child session is a new authorization decision; only matching queued
  // records become visible and eligible for retry.
  watch(() => {
    const s = getProgressScope();
    return s ? `${s.teacherId}:${s.learnerId}` : "";
  }, () => {
    lastMessage.value = ""; lastSynchronized.value = null;
    void refreshQueue(); void syncPending();
  }, { immediate: true });
  window.setInterval(() => { if (navigator.onLine && getProgressScope()) void syncPending(); }, 15000);
}

export function useProgressSync() {
  return {
    online: computed(() => online.value),
    pending: computed(() => pending.value),
    blocked: computed(() => blocked.value),
    syncing: computed(() => syncing.value),
    lastMessage: computed(() => lastMessage.value),
    lastSynchronized: computed(() => lastSynchronized.value),
    refreshQueue, syncPending,
  };
}
