import { useEffect, useMemo, useState } from "react";
import { api } from "../api/client";
import type { ArchiveAdvice, ArchiveStatus, RankingItem } from "../api/types";
import { ArchiveAdvicePanel } from "../components/ArchiveAdvicePanel";
import { ArchiveCandidateList } from "../components/ArchiveCandidateList";
import { ArchiveStatusTabs } from "../components/ArchiveStatusTabs";
import { CandidateComparisonCharts } from "../components/CandidateComparisonCharts";

export function ArchiveEvaluationPage({ sessionId, onBack }: { sessionId: number; onBack: () => void }) {
  const [status, setStatus] = useState<ArchiveStatus>("候选");
  const [candidates, setCandidates] = useState<RankingItem[]>([]);
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [advice, setAdvice] = useState<ArchiveAdvice | undefined>();
  const [loadingAdvice, setLoadingAdvice] = useState(false);

  async function load(nextStatus = status) {
    const items = await api.listArchive(sessionId, nextStatus);
    setCandidates(items);
    setSelectedIds((current) => current.filter((id) => items.some((item) => item.resume_id === id)));
  }

  useEffect(() => {
    load(status);
  }, [sessionId, status]);

  const selectedCandidates = useMemo(
    () => candidates.filter((candidate) => selectedIds.includes(candidate.resume_id)),
    [candidates, selectedIds]
  );

  function toggle(resumeId: number) {
    setSelectedIds((current) => {
      if (current.includes(resumeId)) return current.filter((id) => id !== resumeId);
      return [...current, resumeId].slice(-3);
    });
  }

  async function generateAdvice() {
    if (!selectedIds.length) return;
    setLoadingAdvice(true);
    try {
      setAdvice(await api.createArchiveAdvice(sessionId, status, selectedIds));
    } finally {
      setLoadingAdvice(false);
    }
  }

  async function submitFeedback(type: "认可" | "不认可", reason: string) {
    if (!advice) return;
    await api.submitAdviceFeedback(advice.id, type, reason);
  }

  const adviceIsStale = Boolean(
    advice &&
    (advice.archive_status !== status ||
      advice.resume_ids.slice().sort((left, right) => left - right).join(",") !==
        selectedIds.slice().sort((left, right) => left - right).join(","))
  );

  return (
    <main className="page archivePage">
      <header className="pageHeader">
        <div className="pageHeaderContent">
          <p className="pageEyebrow">Archive Review</p>
          <h1>归档评估</h1>
          <p>查看归档候选人，进行横向对比并反馈 AI 建议</p>
        </div>
        <button className="secondaryButton" onClick={onBack}>返回排名</button>
      </header>
      <ArchiveStatusTabs value={status} onChange={(next) => { setStatus(next); setSelectedIds([]); }} />
      <section className="archiveEvaluationGrid archiveWorkspace">
        <aside className="archiveSidebar">
          <ArchiveCandidateList candidates={candidates} selectedIds={selectedIds} onToggle={toggle} />
        </aside>
        <section className="archiveMain">
          <CandidateComparisonCharts candidates={selectedCandidates} />
          <div className="archiveAdviceSection">
            <ArchiveAdvicePanel
              advice={advice}
              hasSelection={selectedIds.length > 0}
              isStale={adviceIsStale}
              loading={loadingAdvice}
              onGenerate={generateAdvice}
              onFeedback={submitFeedback}
            />
          </div>
        </section>
      </section>
    </main>
  );
}
