# 决策备忘

- 最终选择：方案 D（效率+公平混合）——效率主干（列表驱动+键盘快捷键+批量确认）+ 公平兜底（结构化推翻面板+6类错误+逐维度对照+≥20字理由）
- 选择原因：方案 D 在 5 维度取舍矩阵中总分最高（4.60），且在所有维度上均无短板。取 A 的效率+B 的公平，基于已有 1173 行原型增强，3h 可完成
- 放弃的方案：方案 A 效率优先（推翻留痕质量差）、方案 B 审慎公平（效率不可接受）、方案 C 协作对话（偏离单人场景）、React/Vue 重写（边际收益为零）、实时 LLM API（评审翻车风险）、关键词预过滤（与公平性矛盾）
- 关键证据：hr-demo.html 1173 行覆盖 12/12 功能；性能测试 20 份简历 27 秒 100% 成功率；5 份 Mock 简历 pypdf 提取全部成功无乱码；CSV 导出验证推翻记录完整
- 最大风险：预计算模拟数据与真实 AI 打分的差异——所有验证基于手工设计的模拟数据，切换到真实 LLM 后评分一致性和准确性可能不满足预期
- 失败场景：陈思雨（信息模糊型）被 AI 给低分但实际能力不差；张伟（关键词堆砌型）被 AI 给高分但项目全是课程作业；评审现场如果评委要求演示真实 AI 无法满足
- 如果再给一天，优先验证什么：用真实 LLM 跑一轮打分——不是为了集成进原型，而是为了在答辩中有"我们实测过"的数据

## 决策链路

```text
问题诊断 -> 澄清问题 -> 方案对比 -> MVP 选择 -> 验证结果 -> 最终建议
```

| 步骤 | 证据文件 |
|---|---|
| 问题诊断 | `docs/交付物/diagnosis/problem-diagnosis.md` |
| 澄清问题 | `docs/交付物/diagnosis/clarifying-questions.md` |
| 方案对比 | `docs/交付物/options/solution-options.md`、`docs/交付物/options/tradeoff-matrix.md` |
| MVP 选择 | `docs/交付物/diagnosis/assumptions-and-non-goals.md` |
| 验证结果 | `docs/交付物/validation/cases-and-results.md` |
| 最终建议 | `docs/交付物/decision/final-recommendation.md` |
