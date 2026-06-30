import { Trash2 } from "lucide-react";
import type { PreferenceTimelineItem } from "../api/types";

export function InsightsPreferencesBar({
  items,
  onDelete
}: {
  items: PreferenceTimelineItem[];
  onDelete?: (preferenceId: number) => void;
}) {
  if (!items.length) {
    return (
      <section className="insightsCard">
        <h3>AI 全局偏好积累</h3>
        <div className="emptyState">暂无偏好记录 — HR 提交反馈后 AI 会生成偏好总结</div>
      </section>
    );
  }

  return (
    <section className="insightsCard">
      <h3>AI 全局偏好积累</h3>
      <div className="preferencesBar">
        {items.map((item, idx) => (
          <div key={item.id} className={`preferenceCard ${idx === items.length - 1 ? "latest" : ""}`}>
            <div className="prefHeader">
              <span className="prefIndex">#{idx + 1}</span>
              {onDelete && (
                <button
                  className="iconButton dangerButton prefDeleteButton"
                  title="删除全局偏好"
                  aria-label={`删除全局偏好 ${idx + 1}`}
                  onClick={() => onDelete(item.id)}
                >
                  <Trash2 size={14} />
                </button>
              )}
            </div>
            <p className="prefSummary">{item.summary}</p>
            <span className="prefSource">{item.source_type === "archive_advice_feedback" ? "来自归档反馈" : "来自简历反馈"}</span>
            <span className="prefTime">{item.created_at.slice(0, 16).replace("T", " ")}</span>
          </div>
        ))}
      </div>
    </section>
  );
}
