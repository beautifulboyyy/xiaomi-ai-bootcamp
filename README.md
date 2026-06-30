# 小米 AI Native 训练营 · 课程实践

> 五天密集训练，从 AI 协作认知到完整项目交付的全流程实践。

---

## 课程概览

| 天数 | 主题 | 核心产出 |
|------|------|----------|
| Day 1 | AI Native 角色觉醒 | RAG 课程助手 + 提交规范认知 |
| Day 2 | AI 工作流与 Spec Coding | 任务清单助手 + 上下文包 |
| Day 3 | 全栈项目实战 | TripSplit 旅行 AA 结算助手 |
| Day 4 | 数据分析与机器学习 | Apache 日志分析 + 垃圾邮件过滤 |
| Day 5 | 端到端 AI 产品 | 简历初筛系统 |

---

## Day 1 · AI Native 角色觉醒

**目录**: `day1-demo-students/`

通过三个阶段建立 AI 协作的基本认知：

- **S1 提交包评审** — 对比三份样例（只有代码 / 有 README / 完整证据），理解"证据驱动"的交付标准
- **S2 Bug 修复微练习** — 定位并修复 Python 代码中的 Bug，填写 6 类证据文件
- **S3-S8 RAG 课程助手** — 从需求分析到实现交付，完成一个基于检索增强生成的 FAQ 助手

**关键收获**: 代码只是交付物的一部分，spec / design / ai-log / test-record 等证据文件同样重要。

---

## Day 2 · AI 工作流与 Spec Coding

**目录**: `day2-workflow/`

四个模块深入 AI 协作方法论：

| 模块 | 内容 | 产出 |
|------|------|------|
| `1-workflow` | 提交检查助手工作流设计 | `ai-workflow.md` |
| `2-specCoding` | Spec Coding 三件套实践 | `cli.py` + `eval-cases.json` |
| `3-learningDemo` | 学习任务清单助手 | 命令行工具 |
| `4-agent` | Agent 协作模式探索 | `CLAUDE.md` |

**关键收获**: 先写 spec / plan / tasks，再交给 AI 实现 —— Spec Coding 让 AI 输出可控、可验证。

---

## Day 3 · 全栈项目实战

**目录**: `day3-project/tripSplit/`

**TripSplit · 旅行 AA 结算助手** — 多人旅行共同支出结算工具。

- **前端**: React + Vite + Plain CSS
- **后端**: Python FastAPI + JSON 文件存储
- **核心功能**: 录入账单 → 自动计算余额 → 生成最简转账方案（贪心算法）
- **测试**: 后端 pytest / 前端 vitest

**关键收获**: 从 PRD 到交付的完整流程，体验前后端分离的全栈开发。

---

## Day 4 · 数据分析与机器学习

**目录**: `day4/`

两个独立项目，覆盖数据分析和机器学习的核心流程：

### Project 1: Apache 日志智能清洗与故障分析

- **目标**: 从 56,482 行 Apache 错误日志中自动识别故障原因
- **技术栈**: Python / pandas / re / matplotlib
- **产出**: 结构化日志 CSV → 错误分类 → 可视化图表 → 分析报告
- **测试**: 38 个 pytest 用例

### Project 2: 垃圾邮件智能过滤

- **目标**: 基于 SpamAssassin 数据集（6,052 条邮件）的垃圾邮件分类
- **方法对比**: 规则过滤器（68.32%） vs 朴素贝叶斯（96.78%）
- **产出**: 9 步文本清洗流水线 + 6 维特征提取 + 混淆矩阵 + 分析报告
- **测试**: 28 个 pytest 用例

**关键收获**: 数据驱动的工程实践 —— 从数据清洗、特征工程到模型评估的完整链路。

---

## Day 5 · 端到端 AI 产品

**目录**: `day5/`

**简历初筛系统** — 基于 MiMo 大模型的 HR 简历智能评估工具。

- **前端**: React 19 + TypeScript + ECharts
- **后端**: FastAPI + SQLite + MiMo API
- **核心功能**:
  - 批量上传 PDF 简历，AI 多维度评分（教育、技能、项目、实习）
  - 自适应权重排名 + 候选人标签自动生成
  - 归档管理 + AI 建议生成（含面试问题）
  - 洞察看板 + 反馈学习
- **测试数据**: `input/` 目录下 20+ 份模拟简历

**关键收获**: 从需求分析、方案设计到完整产品交付，体验 AI 产品的全生命周期。

---

## 技术栈总览

| 领域 | 技术 |
|------|------|
| 前端 | React, TypeScript, Vite, ECharts |
| 后端 | Python, FastAPI, SQLite |
| AI/ML | MiMo API, scikit-learn, pandas |
| 测试 | pytest, vitest, Playwright |
| 工具 | Git, Claude Code |

---

## 项目结构

```
xiaomi/
├── day1-demo-students/     # Day1: 提交规范 + RAG 助手
├── day2-workflow/          # Day2: 工作流 + Spec Coding
├── day3-project/           # Day3: TripSplit 全栈项目
├── day4/                   # Day4: 日志分析 + 垃圾邮件过滤
│   ├── project1/           #   Apache 日志分析
│   └── project2/           #   垃圾邮件过滤
└── day5/                   # Day5: 简历初筛系统
```

---

## 快速开始

每个子项目都是独立的，进入对应目录后按其 README 操作即可。通用步骤：

```bash
# 进入项目目录
cd day3-project/tripSplit

# 创建虚拟环境
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# 安装依赖
pip install -r requirements.txt

# 运行项目 / 测试
# 按各项目 README 说明操作
```

---

*训练营时间: 2026 年 6 月*
