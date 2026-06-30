export type ArchiveStatus = "候选" | "淘汰" | "待定";
export type FeedbackType = "认可" | "不认可";

export type JD = {
  id: number;
  title: string;
  education_requirement: string;
  experience_requirement: string;
  required_skills: string[];
  bonus_skills: string[];
  responsibilities: string;
  requirements: string;
  is_preset: boolean;
};

export type Weights = {
  education: number;
  project: number;
  internship: number;
  skill: number;
};

export type RankingItem = {
  id?: number;
  resume_id: number;
  candidate_name: string;
  rank: number;
  overall_score: number;
  overall_summary?: string;
  education_score: number;
  education_summary?: string;
  education_confidence?: "high" | "medium" | "low";
  project_score: number;
  project_summary?: string;
  project_confidence?: "high" | "medium" | "low";
  internship_score: number;
  internship_summary?: string;
  internship_confidence?: "high" | "medium" | "low";
  skill_score: number;
  skill_summary?: string;
  skill_confidence?: "high" | "medium" | "low";
  archive_status?: ArchiveStatus;
  tags?: string[];
};

export type Resume = {
  id: number;
  session_id: number;
  original_filename: string;
  candidate_name: string;
  extracted_text: string;
  upload_status: string;
  upload_error?: string | null;
  created_at: string;
};

export type SessionRead = {
  id: number;
  jd_id: number;
  status: string;
  weights: Weights;
};

export type SessionDetail = {
  session: SessionRead;
  jd: JD;
  resumes: Resume[];
  rankings: RankingItem[];
};

export type FeedbackHistoryItem = {
  id: number;
  type: "resume_feedback";
  candidate_name: string;
  resume_id: number;
  feedback_type: FeedbackType;
  hr_reason: string;
  ai_summary: string;
  created_at: string;
};

export type PreferenceTimelineItem = {
  id: number;
  summary: string;
  source_type: string;
  source_feedback_id: number | null;
  source_advice_feedback_id: number | null;
  created_at: string;
};

export type AdviceFeedbackHistoryItem = {
  id: number;
  advice_id: number;
  archive_status: ArchiveStatus;
  candidate_names: string[];
  feedback_type: FeedbackType;
  hr_reason: string;
  preference_summary: string;
  ai_recommendation: string;
  created_at: string;
};

export type InsightsData = {
  session: { id: number; jd_title: string; status: string; weights: Weights };
  scoring_stats: {
    total_resumes: number;
    scored_count: number;
    unscored_count: number;
    dimension_averages: { education: number; project: number; internship: number; skill: number };
    overall_distribution: { "0-3": number; "4-6": number; "7-8": number; "9-10": number };
  };
  feedback_history: FeedbackHistoryItem[];
  preferences_timeline: PreferenceTimelineItem[];
  advice_feedback_history: AdviceFeedbackHistoryItem[];
  weights_snapshot: Weights;
};

export type ArchiveAdvice = {
  id: number;
  session_id: number;
  archive_status: ArchiveStatus;
  resume_ids: number[];
  advice_json: {
    priority?: string;
    comparison_summary?: string;
    strengths?: string[];
    risks?: string[];
    interview_questions?: string[];
    archive_recommendation?: ArchiveStatus;
  };
  created_at: string;
  updated_at: string;
};
