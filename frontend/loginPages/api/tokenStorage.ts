/**
 * Browser-side credential storage for the login module.
 *
 * Only the active access token, an optional teacher refresh token and the
 * role hint are kept here. Personal learner data is never cached: the store
 * reloads it from GET /api/auth/current-session when the app starts.
 *
 * sessionStorage is deliberate: credentials do not survive closing the tab,
 * which suits shared classroom tablets. The in-memory copy lets the request
 * interceptor keep working if browser storage is unavailable/blocked.
 */
import type { UserRole } from "../types";

export interface StoredAuth {
  accessToken: string;
  refreshToken: string | null;
  role: UserRole;
}

const STORAGE_KEY = "ppdk.login.auth.v1";

let memoryAuth: StoredAuth | null = null;

function getStorage(): Storage | null {
  try {
    return typeof window === "undefined" ? null : window.sessionStorage;
  } catch {
    return null;
  }
}

function isUserRole(value: unknown): value is UserRole {
  return value === "teacher" || value === "child";
}

function copy(auth: StoredAuth): StoredAuth {
  return {
    accessToken: auth.accessToken,
    refreshToken: auth.refreshToken,
    role: auth.role,
  };
}

/** Read the current auth record, validating anything restored from storage. */
export function readStoredAuth(): StoredAuth | null {
  if (memoryAuth) {
    return copy(memoryAuth);
  }

  const storage = getStorage();
  if (!storage) {
    return null;
  }

  try {
    const raw = storage.getItem(STORAGE_KEY);
    if (!raw) {
      return null;
    }

    const parsed = JSON.parse(raw) as Partial<StoredAuth>;
    if (
      typeof parsed.accessToken !== "string" ||
      parsed.accessToken.length === 0 ||
      !isUserRole(parsed.role)
    ) {
      storage.removeItem(STORAGE_KEY);
      return null;
    }

    memoryAuth = {
      accessToken: parsed.accessToken,
      refreshToken:
        typeof parsed.refreshToken === "string" ? parsed.refreshToken : null,
      role: parsed.role,
    };
    return copy(memoryAuth);
  } catch {
    // Malformed JSON or an unavailable storage API: act as signed out.
    try {
      storage.removeItem(STORAGE_KEY);
    } catch {
      // Ignore a second storage failure.
    }
    return null;
  }
}

/** Persist the active credential for the axios interceptor and page reloads. */
export function writeStoredAuth(auth: StoredAuth): void {
  memoryAuth = copy(auth);
  const storage = getStorage();
  if (!storage) {
    return;
  }
  try {
    storage.setItem(STORAGE_KEY, JSON.stringify(auth));
  } catch {
    // The in-memory copy still supports the current page session.
  }
}

/** Remove all locally held credentials. */
export function clearStoredAuth(): void {
  memoryAuth = null;
  const storage = getStorage();
  if (!storage) {
    return;
  }
  try {
    storage.removeItem(STORAGE_KEY);
  } catch {
    // Nothing else can be done if storage is blocked.
  }
}

/** Return the active JWT access token, if any. */
export function getAccessToken(): string | null {
  return readStoredAuth()?.accessToken ?? null;
}
