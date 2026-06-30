import { useEffect, useRef } from "react";
import * as echarts from "echarts";
import type { RankingItem } from "../api/types";

const dimensions = [
  ["学历", "education_score"],
  ["项目", "project_score"],
  ["实习", "internship_score"],
  ["技能", "skill_score"]
] as const;

export function CandidateComparisonCharts({ candidates }: { candidates: RankingItem[] }) {
  const radarRef = useRef<HTMLDivElement | null>(null);
  const barRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!radarRef.current || !barRef.current || !candidates.length) return;
    const radar = echarts.init(radarRef.current);
    const bar = echarts.init(barRef.current);
    radar.setOption({
      tooltip: {},
      legend: { top: 0 },
      radar: { indicator: dimensions.map(([name]) => ({ name, max: 10 })) },
      series: [{
        type: "radar",
        data: candidates.map((candidate) => ({
          name: candidate.candidate_name,
          value: dimensions.map(([, key]) => candidate[key])
        }))
      }]
    });
    bar.setOption({
      tooltip: {},
      legend: { top: 0 },
      xAxis: { type: "category", data: dimensions.map(([name]) => name) },
      yAxis: { type: "value", max: 10 },
      series: candidates.map((candidate) => ({
        type: "bar",
        name: candidate.candidate_name,
        data: dimensions.map(([, key]) => candidate[key])
      }))
    });
    const resize = () => {
      radar.resize();
      bar.resize();
    };
    window.addEventListener("resize", resize);
    return () => {
      window.removeEventListener("resize", resize);
      radar.dispose();
      bar.dispose();
    };
  }, [candidates]);

  if (!candidates.length) return <div className="emptyState">选择候选人后查看图表</div>;

  return (
    <section className="chartGrid">
      <div className="chartPanel" ref={radarRef} />
      <div className="chartPanel" ref={barRef} />
    </section>
  );
}
