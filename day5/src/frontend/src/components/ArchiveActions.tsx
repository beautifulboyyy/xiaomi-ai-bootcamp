const statuses = ["候选", "待定", "淘汰"] as const;

export function ArchiveActions({
  currentStatus,
  onArchive
}: {
  currentStatus?: string;
  onArchive: (status: "候选" | "淘汰" | "待定") => void;
}) {
  return (
    <div className="buttonRow">
      {statuses.map((status) => (
        <button
          className={`archiveButton ${currentStatus === status ? `active status-${status}` : ""}`}
          key={status}
          onClick={() => onArchive(status)}
        >
          {status}
        </button>
      ))}
    </div>
  );
}
