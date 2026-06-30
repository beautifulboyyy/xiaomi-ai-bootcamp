import type { JD, SessionDetail, RankingItem, ArchiveAdvice, ArchiveStatus } from "../src/api/types";

// ── JD ──
export const presetJD: JD = {
  id: 1,
  title: "后端开发工程师",
  education_requirement: "本科",
  experience_requirement: "3年以上",
  required_skills: ["Python", "FastAPI"],
  bonus_skills: ["Docker"],
  responsibilities: "负责后端服务开发",
  requirements: "熟悉 Python",
  is_preset: true,
};

export const customJD: JD = {
  id: 2,
  title: "前端开发工程师",
  education_requirement: "本科",
  experience_requirement: "不限",
  required_skills: ["React", "TypeScript"],
  bonus_skills: [],
  responsibilities: "负责前端开发",
  requirements: "熟悉 React",
  is_preset: false,
};

// ── Rankings ──
export const rankings: RankingItem[] = [
  {
    id: 1,
    resume_id: 101,
    candidate_name: "张三",
    rank: 1,
    overall_score: 88.5,
    overall_summary: "综合素质优秀",
    education_score: 90,
    education_summary: "985本科",
    education_confidence: "high",
    project_score: 85,
    project_summary: "多个项目经验",
    project_confidence: "high",
    internship_score: 80,
    internship_summary: "大厂实习",
    internship_confidence: "medium",
    skill_score: 92,
    skill_summary: "技术栈匹配",
    skill_confidence: "high",
    archive_status: undefined,
    tags: ["985", "大厂经验"],
  },
  {
    id: 2,
    resume_id: 102,
    candidate_name: "李四",
    rank: 2,
    overall_score: 75.0,
    overall_summary: "基础扎实",
    education_score: 80,
    education_summary: "211本科",
    education_confidence: "high",
    project_score: 70,
    project_summary: "少量项目",
    project_confidence: "medium",
    internship_score: 65,
    internship_summary: "无实习",
    internship_confidence: "low",
    skill_score: 78,
    skill_summary: "部分匹配",
    skill_confidence: "medium",
    archive_status: undefined,
    tags: ["211"],
  },
  {
    id: 3,
    resume_id: 103,
    candidate_name: "王五",
    rank: 3,
    overall_score: 62.0,
    overall_summary: "经验不足",
    education_score: 70,
    education_summary: "普通本科",
    education_confidence: "medium",
    project_score: 55,
    project_summary: "课程项目",
    project_confidence: "low",
    internship_score: 50,
    internship_summary: "无实习",
    internship_confidence: "low",
    skill_score: 68,
    skill_summary: "基础技能",
    skill_confidence: "medium",
    archive_status: undefined,
    tags: [],
  },
];

// ── Session ──
export const mockSession: SessionDetail = {
  session: { id: 99, jd_id: 1, status: "ready", weights: { education: 25, project: 25, internship: 25, skill: 25 } },
  jd: presetJD,
  resumes: [
    { id: 101, session_id: 99, original_filename: "zhangsan.pdf", candidate_name: "张三", extracted_text: "...", upload_status: "completed", created_at: "2026-06-26" },
    { id: 102, session_id: 99, original_filename: "lisi.pdf", candidate_name: "李四", extracted_text: "...", upload_status: "completed", created_at: "2026-06-26" },
    { id: 103, session_id: 99, original_filename: "wangwu.pdf", candidate_name: "王五", extracted_text: "...", upload_status: "completed", created_at: "2026-06-26" },
  ],
  rankings,
};

// ── Archive rankings (with status set) ──
export const archiveCandidates: Record<ArchiveStatus, RankingItem[]> = {
  "候选": [{ ...rankings[0], archive_status: "候选" }],
  "待定": [{ ...rankings[1], archive_status: "待定" }],
  "淘汰": [{ ...rankings[2], archive_status: "淘汰" }],
};

// ── Archive advice ──
export const mockArchiveAdvice: ArchiveAdvice = {
  id: 501,
  session_id: 99,
  archive_status: "候选",
  resume_ids: [101],
  advice_json: {
    priority: "高",
    comparison_summary: "张三综合素质突出",
    strengths: ["985背景", "技术栈匹配度高"],
    risks: ["实习经验偏少"],
    interview_questions: ["请描述你最复杂的项目经历"],
    archive_recommendation: "候选",
  },
  created_at: "2026-06-26",
  updated_at: "2026-06-26",
};
