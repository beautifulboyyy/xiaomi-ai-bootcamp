import { useState } from "react";
import type { AdviceFeedbackHistoryItem } from "../api/types";

export function InsightsAdviceFeedbackTable({ items }: { items: AdviceFeedbackHistoryItem[] }) {
  const [expandedIdx, setExpandedIdx] = useState<number | null>(null);

  if (!items.length) {
    return (
      <section className="insightsCard">
        <h3>归档建议反馈记录</h3>
        <div className="emptyState">暂无归档建议反馈 — 在归档评估页生成建议并提交反馈后出现</div>
      </section>
    );
  }

  return (
    <section className="insightsCard">
      <h3>归档建议反馈记录</h3>
      <div className="tableWrapper">
        <table className="adviceTable">
          <thead>
            <tr>
              <th>归档状态</th>
              <th>候选人</th>
              <th>AI 建议</th>
              <th>HR 反馈</th>
              <th>理由</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item, idx) => {
              const isAgree = item.feedback_type === "认可";
              const isExpanded = expandedIdx === idx;
              return (
                <tr key={item.id} className={isExpanded ? "expanded" : ""}>
                  <td><span className="statusTag">{item.archive_status}</span></td>
                  <td>{item.candidate_names.join("、")}</td>
                  <td><span className="aiRecTag">{item.ai_recommendation || "—"}</span></td>
                  <td><span className={`feedbackTag ${isAgree ? "tagAgree" : "tagDisagree"}`}>{item.feedback_type}</span></td>
                  <td>
                    <span className="reasonCell">
                      {isExpanded ? item.hr_reason : item.hr_reason.slice(0, 40) + (item.hr_reason.length > 40 ? "…" : "")}
                    </span>
                    {item.hr_reason.length > 40 && (
                      <button className="linkButton" onClick={() => setExpandedIdx(isExpanded ? null : idx)}>
                        {isExpanded ? "收起" : "展开"}
                      </button>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </section>
  );
}
