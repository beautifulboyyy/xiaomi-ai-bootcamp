const tabs = [
  ["overall", "综合"],
  ["education", "学历"],
  ["project", "项目"],
  ["internship", "实习"],
  ["skill", "技能"]
] as const;

export function RankingTabs({ value, onChange }: { value: string; onChange: (value: string) => void }) {
  return (
    <div className="tabs">
      {tabs.map(([key, label]) => (
        <button className={`tabButton ${value === key ? "active" : ""}`} key={key} onClick={() => onChange(key)}>
          {label}
        </button>
      ))}
    </div>
  );
}
