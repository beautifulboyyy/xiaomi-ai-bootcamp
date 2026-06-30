import type { Weights } from "../api/types";

type WeightKey = keyof Weights;

interface WeightControlsProps {
  weights: Weights;
  modifiedKeys: Set<WeightKey>;
  onChange: (key: WeightKey, value: number) => void;
  onConfirm: () => void;
  saveError: string | null;
  saveSuccess: boolean;
}

export function WeightControls({ weights, modifiedKeys, onChange, onConfirm, saveError, saveSuccess }: WeightControlsProps) {
  const labels: Record<WeightKey, string> = { education: "学历", project: "项目", internship: "实习", skill: "技能" };
  const sum = Object.values(weights).reduce((total, value) => total + value, 0);
  const isValid = sum === 100;
  const showConfirm = modifiedKeys.size > 0;

  return (
    <section className="toolPanel">
      <div className="panelTitleRow">
        <h3>权重</h3>
        <span className={`weightTotal ${!isValid ? "weightTotalError" : ""}`}>
          总计 {sum}%
        </span>
      </div>
      {(Object.keys(labels) as WeightKey[]).map((key) => (
        <label className="weightControl" key={key}>
          <span>
            {labels[key]} {weights[key]}%
            {modifiedKeys.has(key) && <span className="weightModified"> *</span>}
          </span>
          <input
            type="range"
            min="0"
            max="100"
            step="5"
            value={weights[key]}
            onChange={(event) => onChange(key, Number(event.target.value))}
          />
        </label>
      ))}
      {showConfirm && (
        <button
          className="weightConfirmBtn"
          disabled={!isValid}
          onClick={onConfirm}
        >
          确认权重
        </button>
      )}
      {saveSuccess && <div className="weightSuccess">保存成功</div>}
      {saveError && <div className="weightError">{saveError}</div>}
    </section>
  );
}
