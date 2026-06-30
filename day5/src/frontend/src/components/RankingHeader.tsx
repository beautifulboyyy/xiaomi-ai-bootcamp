import { Archive, ArrowLeft, BarChart3, Play, RotateCcw, Trash2 } from "lucide-react";
import type { JD } from "../api/types";

export function RankingHeader({
  jd,
  progress,
  onBack,
  onStartScoring,
  onResetScoring,
  onClearHistory,
  onOpenArchive,
  onOpenInsights
}: {
  jd?: JD;
  progress: string;
  onBack: () => void;
  onStartScoring: () => void;
  onResetScoring: () => void;
  onClearHistory: () => void;
  onOpenArchive: () => void;
  onOpenInsights: () => void;
}) {
  return (
    <header className="rankingHeader">
      <button className="iconButton" title="返回 JD" aria-label="返回 JD 列表" onClick={onBack}><ArrowLeft size={18} /></button>
      <div className="rankingHeaderMain">
        <p className="headerKicker">Screening Workbench</p>
        <h1>{jd?.title ?? "筛选工作台"}</h1>
        <p>{jd ? `${jd.education_requirement} · ${jd.experience_requirement}` : "加载中"}</p>
      </div>
      <div className="rankingHeaderActions">
        {progress && <span className="progressPill">{progress}</span>}
        <button className="secondaryButton" onClick={onOpenInsights}><BarChart3 size={16} /> 反馈洞察</button>
        <button className="secondaryButton" onClick={onOpenArchive}><Archive size={16} /> 归档评估</button>
        <button className="dangerSecondaryButton" onClick={onClearHistory}><Trash2 size={16} /> 清空历史记录</button>
        <button className="dangerSecondaryButton" onClick={onResetScoring}><RotateCcw size={16} /> 重新评估</button>
        <button className="primaryButton" onClick={onStartScoring}><Play size={16} /> 开始评分</button>
      </div>
    </header>
  );
}
