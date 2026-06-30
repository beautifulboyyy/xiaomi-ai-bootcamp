import { useState } from "react";
import { FileText } from "lucide-react";
import { api } from "../api/client";
import type { RankingItem } from "../api/types";
import { ArchiveActions } from "./ArchiveActions";

export function CandidateDetailPanel({
  candidate,
  sessionId,
  onChanged
}: {
  candidate?: RankingItem;
  sessionId: number;
  onChanged: () => void;
}) {
  const [reason, setReason] = useState("");
  const [message, setMessage] = useState("");
  const [archiveMessage, setArchiveMessage] = useState("");
  const [currentArchiveStatus, setCurrentArchiveStatus] = useState<string | undefined>(candidate?.archive_status);

  if (!candidate) {
    return <p className="emptyState">请选择候选人查看评分详情</p>;
  }

  const current = candidate;

  async function archive(status: "候选" | "淘汰" | "待定") {
    await api.archiveResume(current.resume_id, status);
    setCurrentArchiveStatus(status);
    setArchiveMessage(`操作成功，已加入"${status}"名单`);
    setTimeout(() => setArchiveMessage(""), 2000);
    onChanged();
  }

  async function feedback(feedback_type: "认可" | "不认可") {
    if (!reason.trim()) return;
    setMessage("提交中");
    await api.submitFeedback(current.resume_id, feedback_type, reason);
    setReason("");
    setMessage("已提交");
  }

  const dimensions = [
    ["学历", candidate.education_score, candidate.education_summary],
    ["项目", candidate.project_score, candidate.project_summary],
    ["实习", candidate.internship_score, candidate.internship_summary],
    ["技能", candidate.skill_score, candidate.skill_summary]
  ];

  function openResumeFile() {
    const url = api.getResumeFileUrl(sessionId, current.resume_id);
    window.open(url, "_blank");
  }

  return (
    <section className="stack detailPanel">
      <div>
        <div className="candidateNameRow">
          <h2>{candidate.candidate_name}</h2>
          <button className="secondaryButton resumeFileBtn" onClick={openResumeFile} title="查看原始简历">
            <FileText size={16} /> 原始简历
          </button>
        </div>
        <p className="muted">综合分 <span className="detailScore">{candidate.overall_score}</span></p>
      </div>
      <p>{candidate.overall_summary ?? "暂无总结"}</p>
      <div className="scoreList">
        {dimensions.map(([label, score, summary]) => (
          <div className="scoreItem" key={label}>
            <strong className="scoreLabel">
              <span>{label}</span>
              <span className="scoreValue">{score}</span>
            </strong>
            <span>{summary || "暂无依据"}</span>
          </div>
        ))}
      </div>
      <ArchiveActions currentStatus={currentArchiveStatus} onArchive={archive} />
      {archiveMessage && <div className="archiveSuccessMessage">{archiveMessage}</div>}
      <div className="feedbackArea">
        <label className="field">
          HR 反馈原因
          <textarea value={reason} onChange={(event) => setReason(event.target.value)} />
        </label>
        <div className="buttonRow">
          <button className="primaryButton" onClick={() => feedback("认可")}>
            认可
          </button>
          <button className="secondaryButton" onClick={() => feedback("不认可")}>
            不认可
          </button>
        </div>
      </div>
      {message && <p className="muted">{message}</p>}
    </section>
  );
}
