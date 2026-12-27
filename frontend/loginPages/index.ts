/**
 * Public entry point of the User Login Module for other frontend packages.
 *
 * Other members should import the store/composable/types from here instead of
 * reaching into internal files. Only the User Login Module's own public API is
 * exported.
 */
export { useLoginStore } from "./stores/login";
export {
  useLoginSession,
  getActiveLearnerId,
  getCurrentRole,
} from "./composables/useLoginSession";
export type {
  ApiErrorBody,
  ClassroomSession,
  CurrentSessionResponse,
  LearnerPreferences,
  LearnerPreferencesResponse,
  LearnerProfile,
  TeacherProfile,
  UserRole,
} from "./types";
