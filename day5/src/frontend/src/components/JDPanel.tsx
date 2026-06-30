import type { JD } from "../api/types";

export function JDPanel({ jd, onBack }: { jd?: JD; onBack: () => void }) {
  if (!jd) return null;
  return (
    <section className="jdContextCard">
      <div className="jdContextHeader">
        <button className="secondaryButton jdBackButton" onClick={onBack}>
          返回 JD
        </button>
        <span className="label">当前岗位</span>
      </div>
      <h2>{jd.title}</h2>
      <p className="muted">
        {jd.education_requirement} · {jd.experience_requirement}
      </p>
      <div className="chipRow">
        {jd.required_skills.map((skill) => (
          <span className="chip" key={skill}>
            {skill}
          </span>
        ))}
      </div>
      <p className="jdContextText">{jd.responsibilities}</p>
    </section>
  );
}
