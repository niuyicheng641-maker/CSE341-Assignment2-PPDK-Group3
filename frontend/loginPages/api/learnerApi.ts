/** Learner profile / preference REST calls for the login module. */
import type {
  LearnerListResponse,
  LearnerPreferencesResponse,
  PreferenceUpdatePayload,
  UpdatePreferencesResponse,
} from "../types";

import http from "./http";

export const learnerApi = {
  /**
   * GET /api/learner — list the teacher's learners for avatar selection.
   * The calling teacher must have an active classroom session.
   */
  async listLearners(): Promise<LearnerListResponse> {
    const { data } = await http.get<LearnerListResponse>("/learner");
    return data;
  },

  /**
   * GET /api/learner/{id}/preferences — a teacher may read an assigned
   * learner; a child token may read only the learner it was issued for.
   */
  async getPreferences(learnerId: number): Promise<LearnerPreferencesResponse> {
    const { data } = await http.get<LearnerPreferencesResponse>(
      `/learner/${learnerId}/preferences`,
    );
    return data;
  },

  /**
   * PUT /api/learner/{id}/preferences — teacher only. Any subset of fields may
   * be supplied; omitted fields remain unchanged. A child token is rejected
   * by the backend (403) and the response interceptor clears local auth.
   */
  async updatePreferences(
    learnerId: number,
    payload: PreferenceUpdatePayload,
  ): Promise<UpdatePreferencesResponse> {
    const { data } = await http.put<UpdatePreferencesResponse>(
      `/learner/${learnerId}/preferences`,
      payload,
    );
    return data;
  },
};
