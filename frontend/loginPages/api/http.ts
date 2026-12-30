/**
 * Shared axios client for the User Login Module.
 *
 * - Request interceptor: attach the active access token to every API request.
 * - Response interceptor: on 401/403 clear the local credential and send the
 *   browser back to the teacher login page.
 *
 * These checks are only a convenience. The Django backend authenticates and
 * authorises every protected request; the frontend is never trusted for
 * security decisions.
 */
import axios from "axios";

import { clearStoredAuth, getAccessToken } from "./tokenStorage";

function appBaseUrl(): string {
  const base = import.meta.env.BASE_URL || "/";
  return base.endsWith("/") ? base : `${base}/`;
}

function loginUrlForReason(reason: string): string {
  return `${appBaseUrl()}login?reason=${encodeURIComponent(reason)}`;
}

let redirecting = false;

function redirectToLogin(reason: string): void {
  if (typeof window === "undefined" || redirecting) {
    return;
  }
  redirecting = true;
  clearStoredAuth();
  // Use a hard navigation instead of importing the router here. loginPages is
  // a lower-level package than router, so this keeps the dependency direction
  // one-way (router -> loginPages, never loginPages -> router).
  window.location.assign(loginUrlForReason(reason));
}

function isTeacherLoginRequest(url: string | undefined): boolean {
  if (!url) {
    return false;
  }
  // A bad username/password must stay on the form and show the backend's
  // message. Every other 401/403 follows the clear-and-redirect rule.
  return /\/auth\/teacher-login\/?(?:\?|$)/.test(url);
}

const http = axios.create({
  baseURL: "/api",
  timeout: 15000,
  headers: {
    Accept: "application/json",
    "Content-Type": "application/json",
  },
});

http.interceptors.request.use((config) => {
  const token = getAccessToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

http.interceptors.response.use(
  (response) => response,
  (error: unknown) => {
    if (axios.isAxiosError(error)) {
      const status = error.response?.status;
      if (
        (status === 401 || status === 403) &&
        !isTeacherLoginRequest(error.config?.url)
      ) {
        redirectToLogin(status === 401 ? "session_expired" : "not_authorized");
      }
    }
    return Promise.reject(error);
  },
);

export default http;
