import type { LearnerProfile } from "../loginPages";

export const CATEGORIES = [
  { key: "literacy", label: "Literacy" },
  { key: "mathematics", label: "Mathematics" },
  { key: "cognitive", label: "Cognitive Skills" },
  { key: "communication", label: "Communication" },
  { key: "daily_living", label: "Daily Living Skills" },
  { key: "social", label: "Social Skills" },
] as const;
export type Category = typeof CATEGORIES[number]["key"];
export interface ProgressScope { teacherId: number; learnerId: number }
export interface ActivityResult {
  completion_id: string;
  activity_id: string | number;
  category: Category;
  score: number;
  duration_seconds: number;
  completed_at: string;
}
export interface CompletionPayload extends Omit<ActivityResult, "activity_id"> {
  activity_id: string;
  learner_id: number;
  status: "completed";
}
export interface ProgressRecord extends CompletionPayload {
  received_at: string;
  activity_title?: string | null;
  stars?: number | null;
}
export interface ProgressSummary {
  completed: number;
  average_score: number | null;
  duration_seconds: number;
  last_completed_at?: string | null;
}
export interface CategorySummary extends ProgressSummary { category: Category; label: string }
export interface RewardSummary { available: boolean; total_points: number | null; achievements: string[] }
export interface LearnerReport {
  learner: LearnerProfile;
  summary: ProgressSummary;
  categories: CategorySummary[];
  records: ProgressRecord[];
  limit: number;
  offset: number;
  rewards?: RewardSummary;
}
export interface Dashboard {
  summary: ProgressSummary & { learner_count: number };
  learners: { learner: LearnerProfile; summary: ProgressSummary }[];
  categories: CategorySummary[];
}
export interface CompletionResponse { record: ProgressRecord; created: boolean }
