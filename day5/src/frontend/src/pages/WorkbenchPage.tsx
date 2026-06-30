import { useEffect, useState } from "react";
import { X } from "lucide-react";
import { api } from "../api/client";
import type { ArchiveStatus, JD, RankingItem, SessionRead, Weights } from "../api/types";
import { ArchiveOverview } from "../components/ArchiveOverview";
import { CandidateDetailPanel } from "../components/CandidateDetailPanel";
import { JDPanel } from "../components/JDPanel";
import { RankingHeader } from "../components/RankingHeader";
import { RankingTable } from "../components/RankingTable";
import { RankingTabs } from "../components/RankingTabs";
import { ResumeUploadPanel } from "../components/ResumeUploadPanel";
import { WeightControls } from "../components/WeightControls";
import { WorkbenchLayout } from "../components/WorkbenchLayout";

export function WorkbenchPage({
  sessionId,
  onBack,
  onOpenArchive,
  onOpenInsights
}: {
  sessionId: number;
  onBack: () => void;
  onOpenArchive: () => void;
  onOpenInsights: () => void;
}) {
  const [session, setSession] = useState<SessionRead | null>(null);
  const [jd, setJd] = useState<JD | undefined>();
  const [rankings, setRankings] = useState<RankingItem[]>([]);
  const [sortBy, setSortBy] = useState("overall");
  const [selectedId, setSelectedId] = useState<number | undefined>();
  const [progress, setProgress] = useState("");
  const [failedDetails, setFailedDetails] = useState<{ filename: string; error: string }[]>([]);
  const [tempWeights, setTempWeights] = useState<Weights | null>(null);
  const [modifiedKeys, setModifiedKeys] = useState<Set<keyof Weights>>(new Set());
  const [saveError, setSaveError] = useState<string | null>(null);
  const [saveSuccess, setSaveSuccess] = useState(false);

  async function refresh(nextSort = sortBy) {
    const detail = await api.getSession(sessionId);
    setSession(detail.session);
    setJd(detail.jd);
    if (!tempWeights) {
      setTempWeights(detail.session.weights);
    }
    const ranking = await api.getRankings(sessionId, nextSort);
    setRankings(ranking);
  }

  useEffect(() => {
    refresh();
  }, [sessionId]);

  async function changeSort(value: string) {
    setSortBy(value);
    await refresh(value);
  }

  function changeWeight(key: keyof Weights, value: number) {
    if (!tempWeights) return;
    setSaveError(null);
    setSaveSuccess(false);

    const newModifiedKeys = new Set(modifiedKeys);
    newModifiedKeys.add(key);
    setModifiedKeys(newModifiedKeys);

    const newWeights = { ...tempWeights, [key]: value };
    const total = Object.values(newWeights).reduce((sum, w) => sum + w, 0);

    if (total > 100) {
      const unmodifiedKeys = (Object.keys(newWeights) as (keyof Weights)[]).filter(
        (k) => !newModifiedKeys.has(k)
      );
      if (unmodifiedKeys.length === 0) {
        return;
      }
      const excess = total - 100;
      const unmodifiedTotal = unmodifiedKeys.reduce((sum, k) => sum + newWeights[k], 0);
      if (unmodifiedTotal >= excess) {
        let remaining = excess;
        const updatedWeights = { ...newWeights };
        for (const k of unmodifiedKeys) {
          const proportion = updatedWeights[k] / unmodifiedTotal;
          const reduction = Math.min(Math.round(excess * proportion), remaining);
          updatedWeights[k] = Math.max(0, updatedWeights[k] - reduction);
          remaining -= reduction;
        }
        setTempWeights(updatedWeights);
      } else {
        return;
      }
    } else if (total < 100) {
      const unmodifiedKeys = (Object.keys(newWeights) as (keyof Weights)[]).filter(
        (k) => !newModifiedKeys.has(k)
      );
      if (unmodifiedKeys.length > 0) {
        const deficit = 100 - total;
        const unmodifiedTotal = unmodifiedKeys.reduce((sum, k) => sum + newWeights[k], 0);
        if (unmodifiedTotal > 0) {
          let remaining = deficit;
          const updatedWeights = { ...newWeights };
          for (const k of unmodifiedKeys) {
            const proportion = updatedWeights[k] / unmodifiedTotal;
            const addition = Math.min(Math.round(deficit * proportion), remaining);
            updatedWeights[k] += addition;
            remaining -= addition;
          }
          setTempWeights(updatedWeights);
        } else {
          const additionPerKey = Math.floor(deficit / unmodifiedKeys.length);
          const remainder = deficit % unmodifiedKeys.length;
          const updatedWeights = { ...newWeights };
          unmodifiedKeys.forEach((k, i) => {
            updatedWeights[k] = additionPerKey + (i < remainder ? 1 : 0);
          });
          setTempWeights(updatedWeights);
        }
      } else {
        setTempWeights(newWeights);
      }
    } else {
      setTempWeights(newWeights);
    }
  }

  async function confirmWeights() {
    if (!tempWeights) return;
    const total = Object.values(tempWeights).reduce((sum, w) => sum + w, 0);
    if (total !== 100) return;

    try {
      setSaveError(null);
      await api.updateWeights(sessionId, tempWeights);
      const detail = await api.getSession(sessionId);
      setSession(detail.session);
      setModifiedKeys(new Set());
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 2000);
      await refresh(sortBy);
    } catch (err) {
      setSaveError(err instanceof Error ? err.message : "保存权重失败");
    }
  }

  async function archiveCandidate(candidate: RankingItem, status: ArchiveStatus) {
    await api.archiveResume(candidate.resume_id, status);
    await refresh(sortBy);
  }

  function startScoring() {
    setProgress("启动评分");
    setFailedDetails([]);
    const source = new EventSource(`/api/sessions/${sessionId}/scores/stream`);
    source.addEventListener("started", (event) => {
      const payload = JSON.parse((event as MessageEvent).data);
      setProgress(`待评分 ${payload.total} 份`);
    });
    source.addEventListener("progress", (event) => {
      const payload = JSON.parse((event as MessageEvent).data);
      setProgress(`${payload.completed}/${payload.total} 完成，失败 ${payload.failed}`);
    });
    source.addEventListener("score_completed", (event) => {
      const payload = JSON.parse((event as MessageEvent).data);
      setRankings(payload.ranking);
    });
    source.addEventListener("completed", (event) => {
      const payload = JSON.parse((event as MessageEvent).data);
      setRankings(payload.ranking);
      setProgress("评分完成");
      source.close();
    });
    source.addEventListener("score_failed", (event) => {
      const payload = JSON.parse((event as MessageEvent).data);
      const filename = payload.resume?.original_filename || "未知文件";
      const error = payload.error || "未知错误";
      console.error(`评分失败 - ${filename}: ${error}`);
      setFailedDetails(prev => [...prev, { filename, error }]);
    });
    source.onerror = () => {
      setProgress("评分连接中断");
      source.close();
    };
  }

  async function resetScoring() {
    if (!window.confirm("确认要清空所有评分和归档记录，重新评估吗？")) return;
    try {
      await api.resetScores(sessionId);
      setRankings([]);
      setProgress("");
      startScoring();
    } catch (err) {
      setProgress("重置失败");
    }
  }

  async function clearHistory() {
    if (!window.confirm("确认要清空所有历史记录吗？这将删除所有简历、评分和归档记录，需要重新上传简历。")) return;
    try {
      await api.resetSessionHistory(sessionId);
      setRankings([]);
      setProgress("");
      await refresh();
    } catch (err) {
      setProgress("清空失败");
    }
  }

  function closeDetail() {
    setSelectedId(undefined);
  }

  const selected = rankings.find((item) => item.resume_id === selectedId);

  return (
    <main className="page workbenchPage">
      <RankingHeader jd={jd} progress={progress} onBack={onBack} onStartScoring={startScoring} onResetScoring={resetScoring} onClearHistory={clearHistory} onOpenArchive={onOpenArchive} onOpenInsights={onOpenInsights} />
      {failedDetails.length > 0 && (
        <div className="failedDetailsPanel">
          <h4>评分失败详情</h4>
          <ul>
            {failedDetails.map((item, index) => (
              <li key={index}>
                <strong>{item.filename}</strong>: {item.error}
              </li>
            ))}
          </ul>
        </div>
      )}
      <section className="rankingPageGrid">
        <aside className="rankingSidebar">
          <JDPanel jd={jd} onBack={onBack} />
          <ResumeUploadPanel sessionId={sessionId} onUploaded={() => refresh()} />
          {session && tempWeights && (
            <WeightControls
              weights={tempWeights}
              modifiedKeys={modifiedKeys}
              onChange={changeWeight}
              onConfirm={confirmWeights}
              saveError={saveError}
              saveSuccess={saveSuccess}
            />
          )}
          <ArchiveOverview rankings={rankings} />
        </aside>
        <section className="rankingMain">
          <RankingTabs value={sortBy} onChange={changeSort} />
          {progress && progress !== "评分完成" && <div className="rankingLoading">评分结果会实时进入排名列表</div>}
          <div className="rankingTablePanel">
            <RankingTable rankings={rankings} selectedId={selectedId} onSelect={(candidate) => setSelectedId(candidate.resume_id)} onArchive={archiveCandidate} />
          </div>
        </section>
      </section>
      {selected && (
        <div className="dialogBackdrop" onClick={closeDetail}>
          <div className="dialog candidateDialog" onClick={(e) => e.stopPropagation()}>
            <button className="dialogCloseBtn" onClick={closeDetail} aria-label="关闭">
              <X size={20} />
            </button>
            <CandidateDetailPanel candidate={selected} sessionId={sessionId} onChanged={() => refresh()} />
          </div>
        </div>
      )}
    </main>
  );
}
