/**
 * Shared API data contracts for the User Login Module.
 *
 * These types mirror the JSON returned by the Django REST Framework
 * controllers. They are intentionally limited to login, classroom session,
 * learner profile and learner preference data (no activity/reward/progress
 * fields from other members' modules).
 */

export type UserRole = "teacher" | "child";

export interface TeacherProfile {
  id: number;
  username: string;
  first_name: string;
  last_name: string;
  email: string;
}

export interface LearnerProfile {
  id: number;
  display_name: string;
  avatar_key: string;
}

export interface LearnerPreferences {
  font_size: number;
  high_contrast: boolean;
  speech_enabled: boolean;
  speech_rate: number;
}

export interface ClassroomSession {
  id: string;
  opened_at: string;
  closed_at: string | null;
  is_active: boolean;
}

export interface TeacherLoginResponse {
  access: string;
  refresh: string;
  token_type: string;
  expires_in: number;
  role: "teacher";
  teacher: TeacherProfile;
}

export interface TeacherRefreshResponse {
  access: string;
  refresh: string;
  token_type: string;
  expires_in: number;
  role: "teacher";
}

export interface CurrentSessionResponse {
  authenticated: boolean;
  role: UserRole;
  teacher: TeacherProfile;
  classroom_session: ClassroomSession | null;
  active_learner: LearnerProfile | null;
  preferences: LearnerPreferences | null;
}

export interface OpenClassroomSessionResponse {
  detail: string;
  classroom_session: ClassroomSession;
}

export interface CloseClassroomSessionResponse {
  detail: string;
  classroom_session: ClassroomSession | null;
}

export interface LearnerListResponse {
  classroom_session: ClassroomSession;
  learners: LearnerProfile[];
}

export interface LearnerSessionResponse {
  access: string;
  token_type: string;
  expires_in: number;
  role: "child";
  classroom_session: ClassroomSession;
  learner: LearnerProfile;
  preferences: LearnerPreferences;
}

export interface LearnerPreferencesResponse {
  learner: LearnerProfile;
  preferences: LearnerPreferences;
}

export interface UpdatePreferencesResponse extends LearnerPreferencesResponse {
  detail: string;
}

/** Only the editable preference fields; each is optional for an update. */
export type PreferenceUpdatePayload = Partial<LearnerPreferences>;

export interface ApiErrorBody {
  error?: {
    code?: string;
    message?: string;
    details?: unknown;
  };
}
