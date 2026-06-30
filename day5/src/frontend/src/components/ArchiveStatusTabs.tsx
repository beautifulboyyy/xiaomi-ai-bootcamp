import type { ArchiveStatus } from "../api/types";

const statuses: ArchiveStatus[] = ["候选", "待定", "淘汰"];

export function ArchiveStatusTabs({ value, onChange }: { value: ArchiveStatus; onChange: (status: ArchiveStatus) => void }) {
  return (
    <div className="archiveTabs">
      {statuses.map((status) => (
        <button className={value === status ? `archiveTabButton status-${status} active` : `archiveTabButton status-${status}`} key={status} onClick={() => onChange(status)}>
          {status}
        </button>
      ))}
    </div>
  );
}
