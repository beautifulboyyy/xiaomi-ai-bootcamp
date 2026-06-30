import { useState } from "react";
import type { FeedbackHistoryItem } from "../api/types";

function FeedbackEntry({ item }: { item: FeedbackHistoryItem }) {
  const [expanded, setExpanded] = useState(false);
  const isAgree = item.feedback_type === "认可";

  return (
    <li className={`timelineItem ${isAgree ? "agree" : "disagree"}`}>
      <div className="timelineDot" />
      <div className="timelineBody">
        <div className="timelineHeader">
          <span className={`feedbackTag ${isAgree ? "tagAgree" : "tagDisagree"}`}>
            {item.feedback_type}
          </span>
          <strong>{item.candidate_name}</strong>
          <span className="timelineTime">{item.created_at.slice(11, 16)}</span>
        </div>
        <p className="timelineReason">
          {expanded ? item.hr_reason : item.hr_reason.slice(0, 60) + (item.hr_reason.length > 60 ? "…" : "")}
        </p>
        {item.hr_reason.length > 60 && (
          <button className="linkButton" onClick={() => setExpanded(!expanded)}>
            {expanded ? "收起" : "展开"}
          </button>
        )}
      </div>
    </li>
  );
}

export function InsightsFeedbackTimeline({ items }: { items: FeedbackHistoryItem[] }) {
  if (!items.length) {
    return (
      <section className="insightsCard">
        <h3>HR 本轮反馈时间线</h3>
        <div className="emptyState">暂无反馈记录</div>
      </section>
    );
  }

  return (
    <section className="insightsCard">
      <h3>HR 本轮反馈时间线</h3>
      <ul className="feedbackTimeline">
        {items.map((item) => (
          <FeedbackEntry key={item.id} item={item} />
        ))}
      </ul>
    </section>
  );
}
