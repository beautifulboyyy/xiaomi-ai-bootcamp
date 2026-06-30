import type { ArchiveAdvice, ArchiveStatus, FeedbackType, InsightsData, JD, RankingItem, SessionDetail, Weights } from "./types";

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    ...init
  });
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json() as Promise<T>;
}

export const api = {
  listJDs: () => request<JD[]>("/api/jds"),
  createJD: (payload: Omit<JD, "id" | "is_preset">) =>
    request<JD>("/api/jds", { method: "POST", body: JSON.stringify(payload) }),
  createSession: (jd_id: number) =>
    request<{ id: number; jd_id: number; status: string; weights: Weights }>("/api/sessions", {
      method: "POST",
      body: JSON.stringify({ jd_id })
    }),
  getSession: (sessionId: number) => request<SessionDetail>(`/api/sessions/${sessionId}`),
  getRankings: (sessionId: number, sortBy: string) =>
    request<RankingItem[]>(`/api/sessions/${sessionId}/rankings?sort_by=${sortBy}`),
  updateWeights: (sessionId: number, weights: Weights) =>
    request(`/api/sessions/${sessionId}/weights`, { method: "PATCH", body: JSON.stringify({ weights }) }),
  uploadResumes: async (sessionId: number, files: FileList | File[]) => {
    const formData = new FormData();
    Array.from(files).forEach((file) => formData.append("files", file));
    const response = await fetch(`/api/sessions/${sessionId}/resumes`, {
      method: "POST",
      body: formData
    });
    if (!response.ok) {
      throw new Error(await response.text());
    }
    return response.json() as Promise<{ uploaded: unknown[]; failed: { filename?: string; error: string }[] }>;
  },
  archiveResume: (resumeId: number, status: ArchiveStatus) =>
    request(`/api/resumes/${resumeId}/archive`, { method: "PATCH", body: JSON.stringify({ status }) }),
  submitFeedback: (resumeId: number, feedback_type: FeedbackType, hr_reason: string) =>
    request(`/api/resumes/${resumeId}/feedback`, { method: "POST", body: JSON.stringify({ feedback_type, hr_reason }) }),
  deleteJD: (jdId: number) => request<{ id: number; deleted: boolean }>(`/api/jds/${jdId}`, { method: "DELETE" }),
  updateWeight: (sessionId: number, changed_key: keyof Weights, changed_value: number) =>
    request<SessionDetail["session"]>(`/api/sessions/${sessionId}/weights`, {
      method: "PATCH",
      body: JSON.stringify({ changed_key, changed_value })
    }),
  listArchive: (sessionId: number, status: ArchiveStatus, sortBy = "overall") =>
    request<RankingItem[]>(`/api/sessions/${sessionId}/archive?status=${encodeURIComponent(status)}&sort_by=${sortBy}`),
  getArchiveAdvice: (sessionId: number, status: ArchiveStatus, resumeIds: number[]) =>
    request<ArchiveAdvice>(
      `/api/sessions/${sessionId}/archive/advice?status=${encodeURIComponent(status)}&resume_ids=${resumeIds.join(",")}`
    ),
  createArchiveAdvice: (sessionId: number, archive_status: ArchiveStatus, resume_ids: number[]) =>
    request<ArchiveAdvice>(`/api/sessions/${sessionId}/archive/advice`, {
      method: "POST",
      body: JSON.stringify({ archive_status, resume_ids })
    }),
  submitAdviceFeedback: (adviceId: number, feedback_type: FeedbackType, hr_reason: string) =>
    request(`/api/archive-advices/${adviceId}/feedback`, {
      method: "POST",
      body: JSON.stringify({ feedback_type, hr_reason })
    }),
  deleteFeedbackPreference: (preferenceId: number) =>
    request<{ id: number; deleted: boolean }>(`/api/feedback-preferences/${preferenceId}`, { method: "DELETE" }),
  getInsights: (sessionId: number) => request<InsightsData>(`/api/sessions/${sessionId}/insights`),
  getResumeFileUrl: (sessionId: number, resumeId: number) =>
    `/api/sessions/${sessionId}/resumes/${resumeId}/file`,
  listSessionsByJD: (jdId: number) =>
    request<{ id: number; jd_id: number; status: string; weights: Record<string, number> }[]>(`/api/jds/${jdId}/sessions`),
  resetScores: (sessionId: number) =>
    request<{ deleted_scores: number; deleted_archives: number }>(`/api/sessions/${sessionId}/scores`, { method: "DELETE" }),
  resetSessionHistory: (sessionId: number) =>
    request<{ deleted_scores: number; deleted_archives: number; deleted_resumes: number }>(`/api/sessions/${sessionId}/history`, { method: "DELETE" })
};
