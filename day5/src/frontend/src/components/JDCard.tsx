import { Trash2 } from "lucide-react";
import type { JD } from "../api/types";

export function JDCard({ jd, onOpen, onDelete }: { jd: JD; onOpen: () => void; onDelete: () => void }) {
  return (
    <article className="card jdCard">
      <div className="cardHeader">
        <div className="jdCardTitle">
          <p className="label">Job Description</p>
          <h2>{jd.title}</h2>
        </div>
        {jd.is_preset && <span className="badge">预置</span>}
      </div>
      <dl className="metaList jdCardMeta">
        <div>
          <dt>学历</dt>
          <dd>{jd.education_requirement}</dd>
        </div>
        <div>
          <dt>经验</dt>
          <dd>{jd.experience_requirement}</dd>
        </div>
      </dl>
      <div className="skillSection">
        <span className="label">必备技能</span>
        <div className="chipRow">
        {jd.required_skills.map((skill) => (
          <span className="chip" key={skill}>
            {skill}
          </span>
        ))}
        </div>
      </div>
      <div className="cardActions">
        <button className="primaryButton" onClick={onOpen}>进入筛选</button>
        {!jd.is_preset && (
          <button className="iconButton dangerButton" title="删除 JD" aria-label={`删除 ${jd.title}`} onClick={onDelete}>
            <Trash2 size={16} />
          </button>
        )}
      </div>
    </article>
  );
}
