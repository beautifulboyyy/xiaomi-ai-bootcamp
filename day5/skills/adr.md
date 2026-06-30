# /adr - 架构决策记录

## 触发方式

在 Agent 中输入 `/adr`

## 功能说明

记录项目架构决策（Architecture Decision Records），保存在 `docs/` 目录。

## 决策文档位置

- **决策备忘**：`docs/decision/decision-memo.md`
- **最终建议**：`docs/decision/final-recommendation.md`
- **方案对比**：`docs/options/solution-options.md`
- **取舍矩阵**：`docs/options/tradeoff-matrix.md`
- **拒绝方案**：`docs/options/rejected-options.md`

## 决策链路

```text
问题诊断 -> 澄清问题 -> 方案对比 -> MVP 选择 -> 验证结果 -> 最终建议
```

| 步骤 | 证据文件 |
|------|----------|
| 问题诊断 | `docs/diagnosis/problem-diagnosis.md` |
| 澄清问题 | `docs/diagnosis/clarifying-questions.md` |
| 方案对比 | `docs/options/solution-options.md` |
| 验证结果 | `docs/validation/cases-and-results.md` |
| 最终建议 | `docs/decision/final-recommendation.md` |

## ADR 模板

```markdown
# 决策：[决策标题]

- 日期：YYYY-MM-DD
- 状态：已接受 | 已拒绝 | 已替代

## 背景

描述决策背景和问题

## 决策

描述做出的决策

## 方案对比

| 方案 | 优点 | 缺点 | 评分 |
|------|------|------|------|
| 方案 A | ... | ... | X.XX |
| 方案 B | ... | ... | X.XX |

## 后果

### 正面影响
- ...

### 负面影响
- ...

## 关联文件
- ...
```

## 现有决策记录示例

项目已有的决策记录可参考 `docs/decision/decision-memo.md`，包含：
- 方案 D（效率+公平混合）的选择
- 5 维度取舍矩阵评分
- 关键证据和风险分析
