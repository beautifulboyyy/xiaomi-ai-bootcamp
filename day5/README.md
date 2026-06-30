# 简历初筛系统

> **题目编号**：Day5-Day6

## 一句话说明问题

HR 在筛选大量简历时效率低、主观偏差大，需要一个基于 AI 的多维度评估工具来快速初筛候选人并生成归档建议。

## 原型运行方式

### 环境要求

- Python 3.10+
- Node.js 18+

### 1. 配置环境变量

```bash
cp .env.template .env
```

编辑 `.env` 文件，配置 MiMo API：

```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
OPENAI_BASE_URL=https://api.mimo.ai/v1
MODEL_NAME=MiMo-xxx
AI_CONCURRENCY=2
AI_MAX_RETRIES=3
AI_VALIDATION_RETRIES=2
```

### 2. 启动后端

```bash
cd src/backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

后端 API 文档：http://127.0.0.1:8000/docs

### 3. 启动前端

```bash
cd src/frontend
npm install
npm run dev
```

前端访问地址：http://127.0.0.1:5173

## Demo 主路径

1. **选择 JD**：首页选择预设或新建职位描述
2. **上传简历**：批量上传 PDF 简历（`input/` 目录下有测试数据）
3. **AI 评分**：点击"开始评分"，等待 MiMo 多维度打分
4. **查看排名**：在工作台查看候选人排名、权重调整、标签筛选
5. **归档管理**：进入归档页面，按状态分类候选人
6. **生成建议**：点击"生成 AI 建议"，获取归档建议和面试问题
7. **洞察分析**：进入洞察页面，查看评分统计和反馈历史

## 如何验证

### 后端测试

```bash
cd src/backend
pytest
```

### 前端测试

```bash
cd src/frontend
npm run test          # 单元测试
npm run test:e2e      # E2E 测试
```

### 手动验证

1. 用 `input/` 目录下的测试简历上传，验证 AI 评分能正常返回
2. 调整权重滑块，验证排名实时更新
3. 切换归档状态，验证候选人分类正确
4. 生成 AI 建议，验证返回结构化 JSON

## 已知限制

1. **ECharts 包体积**：JS bundle 较大，后续可考虑按需引入
2. **归档建议不支持流式**：当前同步等待 AI 返回
3. **权重归一化边界**：当所有其他维度为 0 时，UI 上需要灰掉滑块
4. **AI 速率限制**：已实现重试机制，但高并发场景下可能受限

## 端到端系统设计摘要

详见 [docs/design/end-to-end-system-design.md](docs/design/end-to-end-system-design.md)

| 层级 | 说明 |
|------|------|
| **用户端** | React 前端，4 个页面：JD 首页、工作台、归档、洞察 |
| **服务端** | FastAPI 后端，8 个 API 模块，分层架构（routes → services → repositories） |
| **数据层** | SQLite，存储 JD、简历、评分、归档、反馈等 |
| **AI 参与** | MiMo 大模型负责简历解析、多维度评分、归档建议生成 |
| **失败处理** | AI 调用失败时自动重试（最多 3 次），评分结果标记 confidence 等级 |

## AI 使用概览

详见 [docs/ai/ai-collaboration-log.md](docs/ai/ai-collaboration-log.md)

| 场景 | AI 模型 | 用途 |
|------|---------|------|
| 简历评分 | MiMo | 解析简历内容，输出教育、技能、项目、实习等维度分数 |
| 归档建议 | MiMo | 基于评分和 JD 生成结构化建议（优先级、优势、风险、面试问题） |
| 标签生成 | MiMo | 从评分理由中提取关键词生成候选人标签 |

## 功能特性

- **JD 管理**：创建、编辑、删除职位描述（支持预设 JD）
- **简历上传**：批量上传 PDF 简历，自动解析内容
- **AI 评分**：基于 MiMo 大模型的多维度评分（教育、技能、项目、实习等）
- **智能排名**：支持自适应权重调整，实时计算候选人排名
- **候选人标签**：自动生成标签（名校、项目强、技能强、实习多、JD匹配、风险待查）
- **归档管理**：候选人分类管理（候选/待定/淘汰）
- **AI 建议**：生成归档建议和面试问题，支持 HR 反馈学习
- **洞察分析**：反馈洞察看板，聚合评分统计、反馈历史、偏好时间线
- **数据可视化**：ECharts 雷达图和柱状图对比候选人

## 技术栈

### 后端

- **框架**：FastAPI 0.115.6
- **数据库**：SQLite
- **AI 模型**：MiMo（OpenAI 兼容接口）
- **PDF 解析**：pypdf
- **测试**：pytest + httpx

### 前端

- **框架**：React 19 + TypeScript
- **构建工具**：Vite
- **图表库**：ECharts 6
- **图标**：Lucide React
- **测试**：Vitest + Playwright

## 项目结构

```
day5/
├── README.md                    # 本文件
├── src/
│   ├── backend/                 # 后端服务
│   │   ├── app/
│   │   │   ├── api/            # API 路由（8 个模块）
│   │   │   ├── db/             # 数据库连接和 Schema
│   │   │   ├── models/         # 领域模型
│   │   │   ├── repositories/   # 数据访问层
│   │   │   ├── services/       # 业务逻辑层（含 AI 服务）
│   │   │   └── main.py         # 应用入口
│   │   └── tests/              # 后端测试（14 个测试文件）
│   └── frontend/                # 前端应用
│       ├── src/
│       │   ├── api/            # API 客户端和类型
│       │   ├── components/     # React 组件（20+）
│       │   ├── pages/          # 页面组件（4 个页面）
│       │   └── App.tsx         # 应用入口
│       └── e2e/                # E2E 测试（4 个 spec）
├── docs/                        # 项目文档
│   ├── diagnosis/               # 问题诊断
│   ├── design/                  # 系统设计
│   ├── options/                 # 方案对比
│   ├── decision/                # 决策记录
│   ├── validation/              # 验证记录
│   ├── ai/                      # AI 协作记录
│   ├── collaboration/           # 团队协作文档
│   ├── reflection/              # 复盘总结
│   └── defense/                 # 答辩材料
├── input/                       # 简历 PDF 测试数据（20+ 份）
└── skills/                      # AI 技能配置
```

## API 接口

### JD 管理

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/api/jds` | 获取 JD 列表 |
| `POST` | `/api/jds` | 创建 JD |
| `DELETE` | `/api/jds/{jd_id}` | 软删除 JD |

### 会话管理

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/api/sessions` | 创建筛选会话 |
| `GET` | `/api/sessions/{id}` | 获取会话详情 |
| `PATCH` | `/api/sessions/{id}/weights` | 更新评分权重 |

### 简历和评分

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/api/sessions/{id}/resumes` | 上传简历 |
| `GET` | `/api/sessions/{id}/scores` | 获取评分结果 |
| `POST` | `/api/sessions/{id}/scoring` | 触发 AI 评分 |

### 归档管理

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/api/sessions/{id}/archive` | 按状态浏览候选人 |
| `POST` | `/api/sessions/{id}/archive/advice` | 生成 AI 建议 |
| `POST` | `/api/archive-advices/{id}/feedback` | 提交建议反馈 |

### 洞察分析

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/api/sessions/{id}/insights` | 获取反馈洞察看板数据 |

## 核心功能详解

### 自适应权重

用户调整某一维度权重时，系统自动归一化其他维度，确保总和为 100%：

```typescript
PATCH /api/sessions/{id}/weights
{
  "changed_key": "education",
  "changed_value": 30
}
```

### 候选人标签

基于评分数据自动生成标签：

- **名校**：education_score ≥ 8 且含 985/211 等关键词
- **项目强** / **技能强**：对应维度 ≥ 8
- **实习多**：internship_score ≥ 8 且含实习/大厂等关键词
- **JD匹配**：overall_score ≥ 8 且含匹配/契合等关键词
- **风险待查**：任一维度 confidence = low

### AI 归档建议

基于已有评分数据和 JD 生成结构化建议：

```json
{
  "priority": "high",
  "comparison_summary": "候选人 A 在技能维度表现突出...",
  "strengths": ["技能匹配度高", "项目经验丰富"],
  "risks": ["教育背景一般"],
  "interview_questions": ["请详细描述项目 X 的技术难点"],
  "archive_recommendation": "建议进入下一轮面试"
}
```

## 开发日志

- **2026-06-27**：文档结构整理 + 全局偏好软删除 + 洞察页面优化 + AI 服务 token 限制
- **2026-06-26**：完成多页评估功能开发 + E2E 测试
- **2026-06-26**：前端归档页面优化 + 增量添加简历功能
