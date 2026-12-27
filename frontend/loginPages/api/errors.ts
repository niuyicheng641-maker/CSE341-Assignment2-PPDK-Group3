/** Convert an axios/backend failure into a short user-facing message. */
import axios from "axios";

import type { ApiErrorBody } from "../types";

export function describeApiError(error: unknown, fallback: string): string {
  if (axios.isAxiosError(error)) {
    const body = error.response?.data as ApiErrorBody | undefined;
    if (typeof body?.error?.message === "string" && body.error.message.trim()) {
      return body.error.message;
    }

    if (!error.response) {
      return "The server could not be reached. Please check the backend and try again.";
    }

    if (error.response.status === 401) {
      return "Authentication failed. Please sign in again.";
    }
    if (error.response.status === 403) {
      return "You are not authorised to perform this action.";
    }
  }

  if (error instanceof Error && error.message) {
    return error.message;
  }
  return fallback;
}
