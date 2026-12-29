import type { ProgressScope } from "../types";
import { sameScope, type QueueEntry } from "./queueCore";

const DB_NAME = "ppdk-member4-progress-v1";
const STORE = "pending_completions";
let connection: Promise<IDBDatabase> | undefined;

function db(): Promise<IDBDatabase> {
  if (!connection) {
    connection = new Promise((resolve, reject) => {
      const req = indexedDB.open(DB_NAME, 1);
      req.onupgradeneeded = () => req.result.createObjectStore(STORE, { keyPath: "completionId" });
      req.onsuccess = () => {
        const result = req.result;
        result.onversionchange = () => { result.close(); connection = undefined; };
        resolve(result);
      };
      req.onerror = () => { connection = undefined; reject(req.error); };
      req.onblocked = () => { connection = undefined; reject(new Error("Local storage is busy.")); };
    });
  }
  return connection;
}

async function transact<T>(mode: IDBTransactionMode, action: (store: IDBObjectStore, resolve: (value: T) => void, reject: (err: unknown) => void) => void): Promise<T> {
  const database = await db();
  return new Promise<T>((resolve, reject) => {
    const tx = database.transaction(STORE, mode);
    let value: T;
    tx.oncomplete = () => resolve(value);
    tx.onerror = () => reject(tx.error ?? new Error("Local storage failed."));
    tx.onabort = () => reject(tx.error ?? new Error("Local storage transaction aborted."));
    action(tx.objectStore(STORE), (v) => { value = v; }, (err) => { reject(err); tx.abort(); });
  });
}

export async function putCompletion(entry: QueueEntry): Promise<void> {
  return transact<void>("readwrite", (store, resolve, reject) => {
    const get = store.get(entry.completionId);
    get.onsuccess = () => {
      const existing = get.result as QueueEntry | undefined;
      if (existing) {
        const keys = Object.keys(entry.payload) as (keyof typeof entry.payload)[];
        if (!sameScope(existing.scope, entry.scope) || keys.some(k => existing.payload[k] !== entry.payload[k])) {
          reject(new Error("Completion ID already refers to a different result."));
          return;
        }
        resolve(undefined);
      } else {
        const add = store.add(entry);
        add.onsuccess = () => resolve(undefined);
      }
    };
  });
}

export async function listCompletions(scope: ProgressScope): Promise<QueueEntry[]> {
  return transact<QueueEntry[]>("readonly", (store, resolve) => {
    const req = store.getAll();
    req.onsuccess = () => resolve((req.result as QueueEntry[])
      .filter(entry => sameScope(entry.scope, scope))
      .sort((a,b) => a.queuedAt - b.queuedAt));
  });
}

export async function removeCompletion(id: string): Promise<void> {
  return transact<void>("readwrite", (store, resolve) => {
    store.delete(id).onsuccess = () => resolve(undefined);
  });
}

export async function blockCompletion(entry: QueueEntry, message: string): Promise<void> {
  return transact<void>("readwrite", (store, resolve) => {
    // Do not resurrect a record deleted by an acknowledgement in another tab.
    const get = store.get(entry.completionId);
    get.onsuccess = () => {
      if (!get.result) { resolve(undefined); return; }
      store.put({ ...get.result, blocked: true, error: message }).onsuccess = () => resolve(undefined);
    };
  });
}
