import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { InsightsData } from "../api/types";
import { InsightsAdviceFeedbackTable } from "../components/InsightsAdviceFeedbackTable";
import { InsightsFeedbackTimeline } from "../components/InsightsFeedbackTimeline";
import { InsightsPreferencesBar } from "../components/InsightsPreferencesBar";
import { InsightsScoringOverview } from "../components/InsightsScoringOverview";

export function InsightsPage({ sessionId, onBack }: { sessionId: number; onBack: () => void }) {
  const [data, setData] = useState<InsightsData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getInsights(sessionId).then((result) => {
      setData(result);
      setLoading(false);
    }).catch(() => setLoading(false));
  }, [sessionId]);

  async function deletePreference(preferenceId: number) {
    if (!window.confirm("确认从全局偏好积累中删除这条规则吗？原始反馈记录会保留。")) return;
    await api.deleteFeedbackPreference(preferenceId);
    setData((current) => current
      ? {
          ...current,
          preferences_timeline: current.preferences_timeline.filter((item) => item.id !== preferenceId)
        }
      : current);
  }

  if (loading) return <main className="page"><div className="rankingLoading">加载反馈洞察数据…</div></main>;
  if (!data) return <main className="page"><div className="emptyState">加载失败</div></main>;

  return (
    <main className="page insightsPage">
      <header className="pageHeader">
        <div className="pageHeaderContent">
          <p className="pageEyebrow">Feedback Insights</p>
          <h1>反馈洞察 — {data.session.jd_title}</h1>
          <p>AI 评分统计、本轮 HR 反馈历史、全局 AI 偏好演化</p>
        </div>
        <button className="secondaryButton" onClick={onBack}>返回排名</button>
      </header>

      <section className="insightsGrid">
        <InsightsScoringOverview data={data} />
        <InsightsFeedbackTimeline items={data.feedback_history} />
      </section>

      <section className="insightsFullRow">
        <InsightsPreferencesBar items={data.preferences_timeline} onDelete={deletePreference} />
      </section>

      <section className="insightsFullRow">
        <InsightsAdviceFeedbackTable items={data.advice_feedback_history} />
      </section>
    </main>
  );
}
