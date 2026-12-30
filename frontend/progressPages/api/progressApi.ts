import http from "../../loginPages/api/http";
import type { LearnerReport } from "../types";

export async function ownProgress(offset = 0): Promise<LearnerReport> {
  const {data} = await http.get<LearnerReport>("/progress/me", { params: {limit: 20, offset} });
  return data;
}
