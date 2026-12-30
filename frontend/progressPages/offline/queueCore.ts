import type { CompletionPayload, ProgressScope } from "../types";

export interface QueueEntry {
  completionId: string;
  scope: ProgressScope;
  payload: CompletionPayload;
  queuedAt: number;
  blocked: boolean;
  error: string | null;
}

export function sameScope(a: ProgressScope | null, b: ProgressScope | null): boolean {
  return !!a && !!b && a.teacherId === b.teacherId && a.learnerId === b.learnerId;
}

export type Delivery =
  | { kind: "accepted" }
  | { kind: "retry"; message: string }
  | { kind: "blocked"; message: string }
  | { kind: "reauth"; message: string };

export function classifyStatus(status: number): Delivery {
  if (status === 200 || status === 201) return { kind: "accepted" };
  if (status === 401 || status === 403) return { kind: "reauth", message: "Re-authenticate the same learner to synchronize." };
  if (status === 408 || status === 425 || status === 429 || status >= 500) return { kind: "retry", message: "Server unavailable; will retry." };
  if (status >= 400 && status < 500) return { kind: "blocked", message: "Record rejected; teacher review required." };
  return { kind: "retry", message: "Unexpected server response; result retained." };
}

export interface QueuePorts {
  currentScope: () => ProgressScope | null;
  online: () => boolean;
  send: (entry: QueueEntry) => Promise<Delivery>;
  remove: (id: string) => Promise<void>;
  block: (entry: QueueEntry, message: string) => Promise<void>;
}

/** Send only records for the verified current identity. Never delete on failure.
 * Acknowledged duplicates have the same success result as a first submission.
 */
export async function drainQueue(entries: QueueEntry[], scope: ProgressScope, ports: QueuePorts) {
  let synced = 0;
  let message = "";
  for (const entry of entries) {
    if (entry.blocked || !sameScope(entry.scope, scope)) continue;
    if (!ports.online() || !sameScope(ports.currentScope(), scope)) break;
    let delivery: Delivery;
    try { delivery = await ports.send(entry); }
    catch { delivery = { kind: "retry", message: "Connection interrupted; result retained." }; }
    if (delivery.kind === "accepted") {
      await ports.remove(entry.completionId);
      synced++;
    } else if (delivery.kind === "blocked") {
      await ports.block(entry, delivery.message);
      message = delivery.message;
    } else {
      message = delivery.message;
      break;
    }
  }
  return { synced, message };
}
