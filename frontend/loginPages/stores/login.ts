/**
 * Global Pinia store for the User Login Module.
 *
 * Keeps login state, the current teacher/classroom session, the selected
 * learner and that learner's saved preferences. The store is only a client
 * mirror: every role/session decision is re-checked by the backend.
 */
import { computed, ref } from "vue";
import { defineStore } from "pinia";

import { authApi } from "../api/authApi";
import { describeApiError } from "../api/errors";
import { learnerApi } from "../api/learnerApi";
import {
  clearStoredAuth,
  readStoredAuth,
  writeStoredAuth,
} from "../api/tokenStorage";
import type {
  ClassroomSession,
  CurrentSessionResponse,
  LearnerPreferences,
  LearnerProfile,
  TeacherProfile,
  UserRole,
} from "../types";

export const useLoginStore = defineStore("login", () => {
  const storedAuth = readStoredAuth();

  const accessToken = ref<string | null>(storedAuth?.accessToken ?? null);
  const refreshToken = ref<string | null>(storedAuth?.refreshToken ?? null);
  const role = ref<UserRole | null>(storedAuth?.role ?? null);

  const teacher = ref<TeacherProfile | null>(null);
  const classroomSession = ref<ClassroomSession | null>(null);
  const activeLearner = ref<LearnerProfile | null>(null);
  const preferences = ref<LearnerPreferences | null>(null);
  const learners = ref<LearnerProfile[]>([]);

  const loading = ref(false);
  const error = ref<string | null>(null);

  const isAuthenticated = computed(() =>
    Boolean(accessToken.value && role.value),
  );
  const activeLearnerId = computed<number | null>(
    () => activeLearner.value?.id ?? null,
  );
  const hasActiveClassroomSession = computed(
    () => Boolean(classroomSession.value?.is_active),
  );

  function persist(
    access: string | null,
    refresh: string | null,
    nextRole: UserRole | null,
  ): void {
    accessToken.value = access;
    refreshToken.value = refresh;
    role.value = nextRole;

    if (access && nextRole) {
      writeStoredAuth({ accessToken: access, refreshToken: refresh, role: nextRole });
    } else {
      clearStoredAuth();
    }
  }

  /** Forget all local state; the backend session is managed separately. */
  function clearSession(): void {
    persist(null, null, null);
    teacher.value = null;
    classroomSession.value = null;
    activeLearner.value = null;
    preferences.value = null;
    learners.value = [];
    error.value = null;
  }

  function applySession(data: CurrentSessionResponse): void {
    role.value = data.role;
    // A child credential never has a refresh token in this module.
    if (data.role === "child") {
      refreshToken.value = null;
    }
    teacher.value = data.teacher;
    classroomSession.value = data.classroom_session;
    activeLearner.value = data.active_learner;
    preferences.value = data.preferences;
    if (!data.active_learner) {
      learners.value = [];
    }

    if (accessToken.value) {
      writeStoredAuth({
        accessToken: accessToken.value,
        refreshToken: refreshToken.value,
        role: data.role,
      });
    }
  }

  /** Sign in a teacher and keep the returned teacher JWTs. */
  async function login(username: string, password: string): Promise<boolean> {
    loading.value = true;
    error.value = null;
    try {
      const data = await authApi.teacherLogin({ username, password });
      persist(data.access, data.refresh, "teacher");
      teacher.value = data.teacher;
      classroomSession.value = null;
      activeLearner.value = null;
      preferences.value = null;
      learners.value = [];
      return true;
    } catch (caught) {
      error.value = describeApiError(
        caught,
        "Sign-in failed. Please check the username and password.",
      );
      return false;
    } finally {
      loading.value = false;
    }
  }

  /** Teacher opens an authorised classroom session for avatar entry. */
  async function openClassroomSession(): Promise<boolean> {
    loading.value = true;
    error.value = null;
    try {
      const data = await authApi.openClassroomSession();
      classroomSession.value = data.classroom_session;
      activeLearner.value = null;
      preferences.value = null;
      learners.value = [];
      return true;
    } catch (caught) {
      error.value = describeApiError(
        caught,
        "Could not open the classroom session.",
      );
      return false;
    } finally {
      loading.value = false;
    }
  }

  /** Teacher destroys the active classroom session. */
  async function closeClassroomSession(): Promise<boolean> {
    loading.value = true;
    error.value = null;
    try {
      await authApi.closeClassroomSession();
      classroomSession.value = null;
      activeLearner.value = null;
      preferences.value = null;
      learners.value = [];
      return true;
    } catch (caught) {
      error.value = describeApiError(
        caught,
        "Could not close the classroom session.",
      );
      return false;
    } finally {
      loading.value = false;
    }
  }

  /** Load the teacher's learners after the backend has validated the session. */
  async function fetchLearners(): Promise<boolean> {
    loading.value = true;
    error.value = null;
    try {
      const data = await learnerApi.listLearners();
      classroomSession.value = data.classroom_session;
      learners.value = data.learners;
      return true;
    } catch (caught) {
      error.value = describeApiError(caught, "Could not load learners.");
      return false;
    } finally {
      loading.value = false;
    }
  }

  /**
   * Select a learner avatar. After this the browser deliberately keeps only
   * the child access token, so a child on a shared tablet cannot switch to
   * teacher mode without a fresh teacher sign-in. The backend still keeps the
   * classroom session active until a teacher closes it.
   */
  async function selectLearner(learnerId: number): Promise<boolean> {
    loading.value = true;
    error.value = null;
    try {
      const data = await authApi.selectLearner(learnerId);
      persist(data.access, null, "child");
      classroomSession.value = data.classroom_session;
      activeLearner.value = data.learner;
      preferences.value = data.preferences;
      learners.value = [];
      return true;
    } catch (caught) {
      error.value = describeApiError(
        caught,
        "Could not open the learner profile.",
      );
      return false;
    } finally {
      loading.value = false;
    }
  }

  /**
   * Ask the backend what the current token is allowed to do.
   *
   * Returns true only for a teacher with an open classroom session or a child
   * with an active session/learner. Throws on transport/authentication errors;
   * 401/403 responses are also handled by the axios interceptor.
   */
  async function verifySession(): Promise<boolean> {
    if (!accessToken.value) {
      clearSession();
      return false;
    }
    const data = await authApi.currentSession();
    applySession(data);
    if (data.role === "teacher") {
      return Boolean(data.classroom_session?.is_active);
    }
    return Boolean(data.classroom_session?.is_active && data.active_learner);
  }

  /** Teacher logout; child mode only clears the local credential. */
  async function logout(): Promise<void> {
    try {
      if (role.value === "teacher" && accessToken.value) {
        await authApi.logout();
      }
    } catch {
      // Local credentials must be discarded even if the server is unreachable.
    } finally {
      clearSession();
    }
  }

  /** Optional helper for teacher-mode token renewal. */
  async function refreshTeacherAccess(): Promise<boolean> {
    if (!refreshToken.value || role.value !== "teacher") {
      return false;
    }
    loading.value = true;
    error.value = null;
    try {
      const data = await authApi.refreshTokens(refreshToken.value);
      persist(data.access, data.refresh, "teacher");
      return true;
    } catch (caught) {
      error.value = describeApiError(
        caught,
        "Could not refresh the teacher session.",
      );
      return false;
    } finally {
      loading.value = false;
    }
  }

  return {
    accessToken,
    refreshToken,
    role,
    teacher,
    classroomSession,
    activeLearner,
    preferences,
    learners,
    loading,
    error,
    isAuthenticated,
    activeLearnerId,
    hasActiveClassroomSession,
    login,
    openClassroomSession,
    closeClassroomSession,
    fetchLearners,
    selectLearner,
    verifySession,
    logout,
    refreshTeacherAccess,
    clearSession,
  };
});
