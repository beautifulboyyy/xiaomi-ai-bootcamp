import { useState } from "react";
import type { ArchiveAdvice } from "../api/types";

function limitItems(items: string[] | undefined) {
  return (items ?? []).filter(Boolean).slice(0, 2);
}

function AdviceFocusList({ title, items }: { title: string; items: string[] }) {
  return (
    <div className="adviceFocusBlock">
      <strong>{title}</strong>
      {items.length ? (
        <ul>
          {items.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      ) : (
        <span className="muted">暂无</span>
      )}
    </div>
  );
}

export function ArchiveAdvicePanel({
  advice,
  hasSelection,
  isStale,
  loading,
  onGenerate,
  onFeedback
}: {
  advice?: ArchiveAdvice;
  hasSelection: boolean;
  isStale: boolean;
  loading: boolean;
  onGenerate: () => void;
  onFeedback: (type: "认可" | "不认可", reason: string) => Promise<void>;
}) {
  const [reason, setReason] = useState("");
  const [feedbackState, setFeedbackState] = useState("");
  const body = advice?.advice_json;
  const strengths = limitItems(body?.strengths);
  const risks = limitItems(body?.risks);
  const questions = limitItems(body?.interview_questions);
  const recommendation = body?.archive_recommendation ?? body?.priority ?? "待判断";

  async function submit(type: "认可" | "不认可") {
    setFeedbackState("提交中");
    await onFeedback(type, reason);
    setFeedbackState("已提交");
    setReason("");
  }

  return (
    <section className="advicePanel">
      <div className="panelTitleRow">
        <h3>AI 归档建议</h3>
        <button className="primaryButton" disabled={loading || !hasSelection} onClick={onGenerate}>
          {advice ? "生成新建议" : "生成建议"}
        </button>
      </div>
      {isStale && <span className="staleAdvicePill">基于上次选择</span>}
      {loading && <div className="rankingLoading">正在基于评分 JSON 生成建议</div>}
      {!body && !loading && <div className="emptyState">选择候选人后生成 AI 建议</div>}
      {body && (
        <div className="adviceContent">
          <div className="adviceDecisionCard">
            <div className="adviceDecisionItem">
              <span>推荐动作</span>
              <strong>{recommendation}</strong>
            </div>
            <div className="adviceDecisionItem">
              <span>关键结论</span>
              <p>{body.comparison_summary || body.priority || "暂无明确结论"}</p>
            </div>
          </div>
          <div className="adviceFocusGrid">
            <AdviceFocusList title="亮点" items={strengths} />
            <AdviceFocusList title="风险" items={risks} />
            <AdviceFocusList title="追问" items={questions} />
          </div>
          <div className="adviceFeedbackArea">
            <strong>反馈</strong>
            <textarea value={reason} onChange={(event) => setReason(event.target.value)} placeholder="补充你对这条建议的判断" />
            <div className="cardActions">
              <button className="secondaryButton" disabled={!reason.trim()} onClick={() => submit("认可")}>认可建议</button>
              <button className="secondaryButton" disabled={!reason.trim()} onClick={() => submit("不认可")}>不认可</button>
              {feedbackState && <span className="muted">{feedbackState}</span>}
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
