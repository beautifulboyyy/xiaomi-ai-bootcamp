import type { RankingItem } from "../api/types";

export function ArchiveOverview({ rankings }: { rankings: RankingItem[] }) {
  const counts = {
    候选: rankings.filter((item) => item.archive_status === "候选").length,
    待定: rankings.filter((item) => item.archive_status === "待定").length,
    淘汰: rankings.filter((item) => item.archive_status === "淘汰").length
  };
  return (
    <div className="overview">
      {Object.entries(counts).map(([key, value]) => (
        <span className="badge" key={key}>
          {key} {value}
        </span>
      ))}
    </div>
  );
}
