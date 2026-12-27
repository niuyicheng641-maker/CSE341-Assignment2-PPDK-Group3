/** Authentication and classroom-session REST calls. */
import type {
  CloseClassroomSessionResponse,
  CurrentSessionResponse,
  LearnerSessionResponse,
  OpenClassroomSessionResponse,
  TeacherLoginResponse,
  TeacherRefreshResponse,
} from "../types";

import http from "./http";

export interface TeacherCredentials {
  username: string;
  password: string;
}

export const authApi = {
  /** POST /api/auth/teacher-login — exchange teacher credentials for JWTs. */
  async teacherLogin(credentials: TeacherCredentials): Promise<TeacherLoginResponse> {
    const { data } = await http.post<TeacherLoginResponse>(
      "/auth/teacher-login",
      credentials,
    );
    return data;
  },

  /** POST /api/auth/token-refresh — exchange a teacher refresh token. */
  async refreshTokens(refresh: string): Promise<TeacherRefreshResponse> {
    const { data } = await http.post<TeacherRefreshResponse>(
      "/auth/token-refresh",
      { refresh },
    );
    return data;
  },

  /** POST /api/auth/open-classroom-session — teacher only. */
  async openClassroomSession(): Promise<OpenClassroomSessionResponse> {
    const { data } = await http.post<OpenClassroomSessionResponse>(
      "/auth/open-classroom-session",
      {},
    );
    return data;
  },

  /** POST /api/auth/close-classroom-session — teacher only, idempotent. */
  async closeClassroomSession(): Promise<CloseClassroomSessionResponse> {
    const { data } = await http.post<CloseClassroomSessionResponse>(
      "/auth/close-classroom-session",
      {},
    );
    return data;
  },

  /** GET /api/auth/current-session — backend-verified role/session state. */
  async currentSession(): Promise<CurrentSessionResponse> {
    const { data } = await http.get<CurrentSessionResponse>(
      "/auth/current-session",
    );
    return data;
  },

  /**
   * POST /api/auth/learner-session — select an avatar.
   *
   * Requires a teacher token and an active classroom session. The response
   * contains a child-scoped access token bound to that learner and session.
   */
  async selectLearner(learnerId: number): Promise<LearnerSessionResponse> {
    const { data } = await http.post<LearnerSessionResponse>(
      "/auth/learner-session",
      { learner_id: learnerId },
    );
    return data;
  },

  /** POST /api/auth/logout — teacher only; revokes tokens and closes session. */
  async logout(): Promise<void> {
    await http.post("/auth/logout", {});
  },
};
