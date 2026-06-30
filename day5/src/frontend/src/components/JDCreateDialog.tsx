import { useState } from "react";
import type { JD } from "../api/types";
import { api } from "../api/client";

const initial = {
  title: "",
  education_requirement: "本科",
  experience_requirement: "不限",
  required_skills: "",
  bonus_skills: "",
  responsibilities: "",
  requirements: ""
};

function splitSkills(value: string) {
  return value
    .split(/[,，]/)
    .map((item) => item.trim())
    .filter(Boolean);
}

export function JDCreateDialog({ onClose, onCreated }: { onClose: () => void; onCreated: (jd: JD) => void }) {
  const [form, setForm] = useState(initial);
  const [error, setError] = useState("");

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    setError("");
    try {
      const jd = await api.createJD({
        title: form.title,
        education_requirement: form.education_requirement,
        experience_requirement: form.experience_requirement,
        required_skills: splitSkills(form.required_skills),
        bonus_skills: splitSkills(form.bonus_skills),
        responsibilities: form.responsibilities,
        requirements: form.requirements
      });
      onCreated(jd);
    } catch (exc) {
      setError(exc instanceof Error ? exc.message : "创建失败");
    }
  }

  function update(key: keyof typeof form, value: string) {
    setForm((current) => ({ ...current, [key]: value }));
  }

  return (
    <div className="dialogBackdrop" role="presentation">
      <form className="dialog formGrid" onSubmit={submit}>
        <div className="cardHeader">
          <h2>新建 JD</h2>
          <button className="secondaryButton" type="button" onClick={onClose}>
            关闭
          </button>
        </div>
        <label className="field">
          岗位名称
          <input value={form.title} onChange={(event) => update("title", event.target.value)} required />
        </label>
        <div className="twoColumn">
          <label className="field">
            学历要求
            <input value={form.education_requirement} onChange={(event) => update("education_requirement", event.target.value)} required />
          </label>
          <label className="field">
            经验要求
            <input value={form.experience_requirement} onChange={(event) => update("experience_requirement", event.target.value)} required />
          </label>
        </div>
        <label className="field">
          必备技能
          <input value={form.required_skills} onChange={(event) => update("required_skills", event.target.value)} placeholder="Python, FastAPI" required />
        </label>
        <label className="field">
          加分技能
          <input value={form.bonus_skills} onChange={(event) => update("bonus_skills", event.target.value)} placeholder="Docker, RAG" />
        </label>
        <label className="field">
          岗位职责
          <textarea value={form.responsibilities} onChange={(event) => update("responsibilities", event.target.value)} required />
        </label>
        <label className="field">
          任职要求
          <textarea value={form.requirements} onChange={(event) => update("requirements", event.target.value)} required />
        </label>
        {error && <p className="errorText">{error}</p>}
        <button className="primaryButton" type="submit">
          创建并进入
        </button>
      </form>
    </div>
  );
}
