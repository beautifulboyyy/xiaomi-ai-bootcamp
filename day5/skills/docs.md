# /docs - 文档同步

## 触发方式

在 Agent 中输入 `/docs`

## 功能说明

检查和同步 `docs/` 目录下的项目文档。

## 文档目录结构

```
docs/
├── ai/
│   ├── accepted-and-rejected-ai-advice.md    # AI 建议采纳记录
│   └── ai-collaboration-log.md               # AI 协作日志
├── collaboration/
│   ├── decision-log.md                       # 决策日志
│   ├── issue-log.md                          # 问题日志
│   ├── meeting-minutes.md                    # 会议纪要
│   └── role-division.md                      # 角色分工
├── decision/
│   ├── decision-memo.md                      # 决策备忘
│   └── final-recommendation.md               # 最终建议
├── defense/
│   └── defense-outline.md                    # 答辩大纲
├── design/
│   └── end-to-end-system-design.md           # 端到端系统设计
├── diagnosis/
│   ├── assumptions-and-non-goals.md          # 假设与非目标
│   ├── clarifying-questions.md               # 澄清问题
│   └── problem-diagnosis.md                  # 问题诊断
├── options/
│   ├── rejected-options.md                   # 拒绝方案
│   ├── solution-options.md                   # 解决方案
│   └── tradeoff-matrix.md                    # 取舍矩阵
├── reflection/
│   ├── individual-contributions.md           # 个人贡献
│   └── team-retrospective.md                 # 团队复盘
└── validation/
    ├── cases-and-results.md                  # 案例与结果
    ├── review-record.md                      # 评审记录
    ├── risk-and-edge-cases.md                # 风险与边界
    └── validation-plan.md                    # 验证计划
```

## 文档检查清单

| 分类 | 文档 | 状态 |
|------|------|------|
| AI 协作 | ai-collaboration-log.md | 待检查 |
| AI 协作 | accepted-and-rejected-ai-advice.md | 待检查 |
| 团队协作 | role-division.md | 待检查 |
| 团队协作 | meeting-minutes.md | 待检查 |
| 团队协作 | issue-log.md | 待检查 |
| 团队协作 | decision-log.md | 待检查 |
| 决策 | decision-memo.md | 待检查 |
| 决策 | final-recommendation.md | 待检查 |
| 设计 | end-to-end-system-design.md | 待检查 |
| 诊断 | problem-diagnosis.md | 待检查 |
| 诊断 | clarifying-questions.md | 待检查 |
| 诊断 | assumptions-and-non-goals.md | 待检查 |
| 方案 | solution-options.md | 待检查 |
| 方案 | rejected-options.md | 待检查 |
| 方案 | tradeoff-matrix.md | 待检查 |
| 验证 | validation-plan.md | 待检查 |
| 验证 | cases-and-results.md | 待检查 |
| 验证 | risk-and-edge-cases.md | 待检查 |
| 验证 | review-record.md | 待检查 |
| 答辩 | defense-outline.md | 待检查 |
| 复盘 | team-retrospective.md | 待检查 |
| 复盘 | individual-contributions.md | 待检查 |

## 同步规则

1. **检查完整性**：确认所有文档存在且非空
2. **检查时效性**：文档最后修改时间是否在合理范围内
3. **检查关联性**：决策文档是否引用了正确的诊断和验证文档
4. **生成报告**：输出文档状态摘要
