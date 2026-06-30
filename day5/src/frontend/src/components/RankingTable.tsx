import type { ArchiveStatus, RankingItem } from "../api/types";
import { CandidateTags } from "./CandidateTags";

const statuses: ArchiveStatus[] = ["候选", "待定", "淘汰"];

export function RankingTable({
  rankings,
  selectedId,
  onSelect,
  onArchive
}: {
  rankings: RankingItem[];
  selectedId?: number;
  onSelect: (candidate: RankingItem) => void;
  onArchive: (candidate: RankingItem, status: ArchiveStatus) => void;
}) {
  return (
    <table className="rankingTable">
      <thead>
        <tr>
          <th>排名</th>
          <th>候选人</th>
          <th>总分</th>
          <th>维度</th>
          <th>标签</th>
          <th>归档</th>
        </tr>
      </thead>
      <tbody>
        {rankings.map((item) => (
          <tr className={item.resume_id === selectedId ? "selectedRow rankingRowEnter" : "rankingRowEnter"} key={item.resume_id} onClick={() => onSelect(item)}>
            <td className="rankCell">#{item.rank}</td>
            <td>
              <strong>{item.candidate_name}</strong>
              <p className="muted candidateSummary">{item.overall_summary ?? "等待 AI 摘要"}</p>
            </td>
            <td className="scoreCell">{item.overall_score}</td>
            <td className="dimensionCell">{item.education_score}/{item.project_score}/{item.internship_score}/{item.skill_score}</td>
            <td><CandidateTags tags={item.tags} /></td>
            <td>
              <div className="archiveInlineActions">
                {statuses.map((status) => (
                  <button
                    type="button"
                    className={item.archive_status === status ? `archiveButton status-${status} active` : `archiveButton status-${status}`}
                    key={status}
                    onClick={(event) => {
                      event.stopPropagation();
                      onArchive(item, status);
                    }}
                  >
                    {status}
                  </button>
                ))}
              </div>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
