# 团队分工

## 团队信息

- 团队名称：简历初筛系统团队
- 项目名称：AI 简历初筛系统
- 成员：李、马、杨子杰

## 角色分工

| 成员 | 角色 | 负责模块 | 今日交付物 | 证据位置 |
|---|---|---|---|---|
| 李 | Product Owner / Tech Lead / 实验验证Owner | **整体架构基础构建**：前后端项目骨架搭建、目录结构设计、依赖管理（requirements.txt / package.json）；**开发测试框架构建**：pytest 配置（conftest.py / pytest.ini）、httpx 测试客户端、测试 fixtures；**AI 流程核心算法决策**（与马共同参与）：打分维度讨论、prompt 设计评审、并发策略确定；**实验测试与实施**：Mock PDF 生成验证（20 份简历）、pypdf 提取质量验证、API 并发性能测试（test_sorting.py / test_streaming.py，20 份简历 27 秒）、流式推送验证；**JD 界面导入相关接口**：routes_jds.py、jd_repo.py、JD 预设数据（seed.py）；**前后端性能优化**：SSE 流式推送优化、并发 Semaphore 策略、前端渲染优化；**前端界面调整优化**：最终前端设计测试和优化 | `src/backend/app/main.py`、`src/backend/app/db/schema.py`、`src/backend/requirements.txt`、`src/backend/pytest.ini`、`src/backend/tests/conftest.py`、`src/backend/app/api/routes_jds.py`、`src/backend/app/repositories/jd_repo.py`、`src/backend/app/db/seed.py`、`D:/code/xiaomi/测试文件/test_sorting/`、`D:/code/xiaomi/测试文件/简历生成/`、`docs/交付物/diagnosis/` | 会议纪要行动项 + git 提交记录 |
| 马 | Backend / AI Workflow Owner | **权重模块调研**：权重滑块设计、主排名+细分排名的构想（综合榜 + 4 个单维度榜）；**粗排功能接口**：routes_scoring.py、scoring_service.py、ai_service.py、ranking_service.py；**AI 打分 prompt 设计**（与李共同讨论）：4 维度评分 rubric、JSON 输出格式、temperature=0.1；**SSE 流式推送实现**：analyze-stream 端点；**数据库表结构**：candidates、ai_analyses、reviews 表设计 | `src/backend/app/api/routes_scoring.py`、`src/backend/app/services/scoring_service.py`、`src/backend/app/services/ai_service.py`、`src/backend/app/services/ranking_service.py`、`src/backend/app/models/scoring.py`、`docs/交付物/design/` | 会议纪要行动项 |
| 杨子杰 | UX / Client Owner / QA / Delivery Owner | **HR 功能操作接口**：routes_sessions.py、routes_resumes.py、routes_archive.py、routes_feedback.py；**HR 复核工作台前端**（基于 hr-demo.html 增强，12 个功能）；**HR 操作设计**（11 个操作 + 结构化推翻面板）；**AI 协作记录**（6/6 类覆盖 + 8 条日志 + Prompt 快照）；**22 份 docs 文档整合填写**；**答辩大纲**；**仓库管理**；**导出 CSV 验证** | `src/backend/app/api/routes_sessions.py`、`src/backend/app/api/routes_resumes.py`、`src/backend/app/api/routes_archive.py`、`src/backend/app/api/routes_feedback.py`、`frontend/`、`docs/交付物/`（全部 22 份文档） | 会议纪要行动项 |

## 端到端责任映射

| 模块 | 负责人 | 备份人 | 验收证据 |
|---|---|---|---|
| 问题诊断 | 李 | 全体 | `docs/交付物/diagnosis/problem-diagnosis.md` |
| 澄清问题 | 杨 | 全体 | `docs/交付物/diagnosis/clarifying-questions.md` |
| 方案对比 | 杨 | 全体 | `docs/交付物/options/` |
| 整体架构基础构建 | 李 | 马 | `src/backend/app/main.py`、`src/backend/app/db/schema.py`、`src/frontend/package.json` |
| 开发测试框架构建 | 李 | 马 | `src/backend/pytest.ini`、`src/backend/tests/conftest.py`、`src/frontend/playwright.config.ts` |
| AI 流程核心算法 | 李 + 马 | — | `docs/交付物/ai/`、`src/backend/app/services/ai_service.py` |
| 实验测试与实施 | 李 | 马 | `D:/code/xiaomi/测试文件/test_sorting/`、`D:/code/xiaomi/测试文件/简历生成/` |
| 前端/客户端/小程序 | 杨（主体）→ 李（最终优化） | — | `frontend/` |
| 管理端/审核端 | 不适用 | — | 单人 HR，复核工作台即管理端 |
| 服务端/规则层 | 马（粗排）+ 杨（HR操作）+ 李（JD+架构） | — | `src/backend/app/` |
| 数据流 | 李 + 马 | — | `docs/交付物/design/end-to-end-system-design.md` |
| 前后端性能优化 | 李 | 马 | SSE 流式推送、并发 Semaphore、前端渲染优化 |
| AI 协作日志 | 杨 | 全体 | `docs/交付物/ai/` |
| 测试与 Review | 李（后端测试）+ 杨（前端测试） | 马 | `docs/交付物/validation/`、`src/backend/tests/` |
| 最终提交包 | 全体 | — | 提交前互相 Review |

## 工作规则

1. 每次会议必须有纪要。
2. 每个任务必须有负责人。
3. 每个负责人必须留下证据。
4. AI 关键建议必须记录采纳或拒绝原因。
5. 代码、文档、测试必须在提交前互相 Review。

## 个人贡献证据要求

每个人至少留下 3 类证据：

- 文件或模块负责人记录。
- 会议行动项或决策记录。
- AI 协作日志、测试记录、Review 记录、提交记录中的至少一类。
