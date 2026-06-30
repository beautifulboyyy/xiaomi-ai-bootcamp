import { useEffect, useRef } from "react";
import * as echarts from "echarts";
import type { InsightsData } from "../api/types";

export function InsightsScoringOverview({ data }: { data: InsightsData }) {
  const chartRef = useRef<HTMLDivElement>(null);
  const { scoring_stats: stats } = data;

  useEffect(() => {
    if (!chartRef.current) return;
    const chart = echarts.init(chartRef.current);

    const dims = stats.dimension_averages;
    chart.setOption({
      tooltip: { trigger: "axis" },
      grid: { left: 50, right: 20, top: 20, bottom: 30 },
      xAxis: {
        type: "category",
        data: ["教育", "项目", "实习", "技能"],
        axisLabel: { fontSize: 12 }
      },
      yAxis: { type: "value", min: 0, max: 10, interval: 2 },
      series: [{
        type: "bar",
        data: [
          { value: dims.education, itemStyle: { color: "#5470c6" } },
          { value: dims.project, itemStyle: { color: "#91cc75" } },
          { value: dims.internship, itemStyle: { color: "#fac858" } },
          { value: dims.skill, itemStyle: { color: "#ee6666" } }
        ],
        barWidth: 40,
        label: { show: true, position: "top", fontSize: 12, fontWeight: "bold" }
      }]
    });

    return () => chart.dispose();
  }, [stats]);

  return (
    <section className="insightsCard">
      <h3>AI 评分总览</h3>
      <div className="insightsStatRow">
        <div className="insightsStat"><strong>{stats.total_resumes}</strong><span>总简历</span></div>
        <div className="insightsStat"><strong>{stats.scored_count}</strong><span>已评分</span></div>
        <div className="insightsStat"><strong>{stats.unscored_count}</strong><span>未评分</span></div>
      </div>
      <div ref={chartRef} style={{ height: 220 }} />
      <div className="insightsDistRow">
        {Object.entries(stats.overall_distribution).map(([range, count]) => (
          <span key={range} className="insightsDistTag">
            {range}分: {count}人
          </span>
        ))}
      </div>
    </section>
  );
}
