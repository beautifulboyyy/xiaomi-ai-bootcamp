import { useState } from "react";
import { api } from "../api/client";

export function ResumeUploadPanel({ sessionId, onUploaded }: { sessionId: number; onUploaded: () => void }) {
  const [status, setStatus] = useState("");

  async function upload(files: FileList) {
    if (!files.length) return;
    setStatus("上传中");
    const result = await api.uploadResumes(sessionId, files);
    setStatus(`已上传 ${result.uploaded.length} 份，失败 ${result.failed.length} 份`);
    onUploaded();
  }

  const inputId = `resume-upload-${sessionId}`;

  return (
    <section className="toolPanel">
      <div className="panelTitleRow">
        <h3>简历上传</h3>
        {status && <span className="muted">{status}</span>}
      </div>
      <input
        id={inputId}
        className="hiddenFileInput"
        type="file"
        accept="application/pdf"
        multiple
        onChange={(event) => event.target.files && upload(event.target.files)}
      />
      <label className="primaryButton uploadLabel" htmlFor={inputId}>上传简历</label>
    </section>
  );
}
