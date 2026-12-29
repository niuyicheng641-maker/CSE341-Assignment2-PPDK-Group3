import http from "../../loginPages/api/http";
import { learnerApi } from "../../loginPages/api/learnerApi";
import type { Dashboard, LearnerReport } from "../../progressPages/types";
export { learnerApi };

export const dashboardApi = {
  async overview(): Promise<Dashboard> {
    return (await http.get<Dashboard>("/dashboard")).data;
  },
  async report(learnerId: number, offset = 0, limit = 20): Promise<LearnerReport> {
    return (await http.get<LearnerReport>(`/dashboard/learner/${learnerId}/report`, {params:{offset,limit}})).data;
  },
};
