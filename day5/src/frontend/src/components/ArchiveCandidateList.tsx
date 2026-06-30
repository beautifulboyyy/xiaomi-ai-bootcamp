import type { RankingItem } from "../api/types";
import { CandidateTags } from "./CandidateTags";

export function ArchiveCandidateList({
  candidates,
  selectedIds,
  onToggle
}: {
  candidates: RankingItem[];
  selectedIds: number[];
  onToggle: (resumeId: number) => void;
}) {
  if (!candidates.length) return <div className="emptyState">当前归档下还没有候选人</div>;
  return (
    <div className="archiveCandidateList">
      {candidates.map((candidate) => (
        <button
          className={selectedIds.includes(candidate.resume_id) ? "archiveCandidate active" : "archiveCandidate"}
          key={candidate.resume_id}
          onClick={() => onToggle(candidate.resume_id)}
        >
          <strong>{candidate.candidate_name}</strong>
          <span>综合分 {candidate.overall_score}</span>
          <CandidateTags tags={candidate.tags} />
        </button>
      ))}
    </div>
  );
}
