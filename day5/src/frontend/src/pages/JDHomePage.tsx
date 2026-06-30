import { useEffect, useState } from "react";
import { Plus } from "lucide-react";
import { api } from "../api/client";
import type { JD } from "../api/types";
import { JDCard } from "../components/JDCard";
import { JDCreateDialog } from "../components/JDCreateDialog";

export function JDHomePage({ onOpenSession }: { onOpenSession: (id: number) => void }) {
  const [jds, setJds] = useState<JD[]>([]);
  const [creating, setCreating] = useState(false);

  useEffect(() => {
    api.listJDs().then(setJds);
  }, []);

  async function openJD(jdId: number) {
    const sessions = await api.listSessionsByJD(jdId);
    if (sessions.length > 0) {
      onOpenSession(sessions[0].id);
    } else {
      const session = await api.createSession(jdId);
      onOpenSession(session.id);
    }
  }

  async function deleteJD(jd: JD) {
    if (!window.confirm(`确认删除「${jd.title}」吗？历史筛选会话不会被删除。`)) return;
    await api.deleteJD(jd.id);
    setJds((items) => items.filter((item) => item.id !== jd.id));
  }

  return (
    <main className="page homePage">
      <header className="pageHeader">
        <div className="pageHeaderContent">
          <p className="pageEyebrow">Resume Screening Ops</p>
          <h1>简历初筛系统</h1>
          <p>选择岗位后导入 PDF 简历并启动 AI 粗筛。</p>
          <div className="headerMetricStrip" aria-label="工作台概览">
            <span className="headerMetric">{jds.length} 个岗位</span>
            <span className="headerMetric">AI 多维评分</span>
            <span className="headerMetric">HR 归档留痕</span>
          </div>
        </div>
        <button className="primaryButton" onClick={() => setCreating(true)}>
          <Plus size={16} /> 新建 JD
        </button>
      </header>
      <section className="jdGrid">
        {jds.map((jd) => (
          <JDCard key={jd.id} jd={jd} onOpen={() => openJD(jd.id)} onDelete={() => deleteJD(jd)} />
        ))}
      </section>
      {creating && <JDCreateDialog onClose={() => setCreating(false)} onCreated={(jd) => openJD(jd.id)} />}
    </main>
  );
}
