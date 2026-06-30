# 个人贡献

| 成员 | 角色 | 关键贡献 | 证据文件/提交/会议行动项 | AI 使用证据 | 测试或 Review 证据 | 自评分 |
|---|---|---|---|---|---|---|
| 李 | Product Owner / Tech Lead / 实验验证Owner | **整体架构基础构建**：前后端项目骨架搭建（main.py + App.tsx）、目录结构设计（api/db/models/repositories/services 五层架构）、依赖管理（requirements.txt + package.json）、Docker Compose 配置；**开发测试框架构建**：pytest 配置（conftest.py + pytest.ini）、httpx 测试客户端、测试 fixtures；**AI 流程核心算法决策**（与马共同）：打分维度讨论（3→4 维度）、prompt 设计评审、并发策略确定（Semaphore + 429 重试）；**实验测试与实施**：Mock PDF 生成验证（20 份）、pypdf 提取验证、API 并发性能测试（test_sorting.py 20 份 15.86s + test_streaming.py 20 份 27.50s）、流式推送验证；**JD 界面导入接口**：routes_jds.py、jd_repo.py、JD 预设数据；**前后端性能优化**：SSE 流式推送优化、并发控制、前端渲染优化；**前端界面最终调整优化**；**问题诊断文档主导**；**方案对比分析主导**；**反馈学习机制设计**；**AI评分并发与限流强化**：并发5→2、Retry-After头解析、全局信号量、抖动退避；**AI服务token限制**：completion_tokens限制+优化prompt；**洞察页面优化**：insights_service改用repository层接口；**测试补充**：test_ai_service、test_archive_advice、test_archive_feedback、test_insights | `src/backend/app/main.py`、`src/backend/app/db/schema.py`、`src/backend/requirements.txt`、`src/backend/pytest.ini`、`src/backend/tests/conftest.py`、`src/backend/app/api/routes_jds.py`、`src/backend/app/services/scoring_service.py`、`src/backend/app/services/ai_service.py`、`src/backend/app/services/insights_service.py`、`D:/code/xiaomi/测试文件/test_sorting/`、`D:/code/xiaomi/测试文件/简历生成/`、`docs/交付物/diagnosis/`、`docker-compose.yml` | AI 辅助分析 5 类公平性场景的覆盖度；AI 辅助 FastAPI 路由设计评审；AI 辅助五层架构设计；AI 辅助开发测试框架设计；AI 辅助限流强化方案设计 | 并发性能测试（20 份 15.86s/27.50s）；流式推送验证；Mock PDF 生成→pypdf 提取→文本质量验证；pytest 测试框架搭建；问题诊断文档编写；限流强化验证（100%成功率）；token限制验证；测试覆盖率提升 | 90 |
| 马 | Backend / AI Workflow Owner | **权重模块调研**：权重滑块设计、主排名+细分排名的构想（综合榜 + 4 个单维度榜）；**粗排功能接口**：routes_scoring.py、scoring_service.py、ai_service.py、ranking_service.py；**AI 打分 prompt 设计**（与李共同讨论）：4 维度评分 rubric、JSON 输出格式、temperature=0.1；**SSE 流式推送实现**：analyze-stream 端点；**数据库表结构**：candidates、ai_analyses、reviews 表设计；**HR 复筛卡片交互优化**：候选人详情弹窗、归档按钮状态增强；**原始简历查看功能**：PDF在线预览；**权重调整bug修复**：用户修改维度锁定+未修改自适应；**清空记录与重新评估功能**：三个按钮+并发优化；**历史记录保存功能**：复用已有session；**全局偏好软删除**：feedback_preferences表移除外键约束+新增deleted_at字段；**洞察页面优化**：偏好删除按钮+session不存在404处理+UI文案优化 | `src/backend/app/api/routes_scoring.py`、`src/backend/app/services/scoring_service.py`、`src/backend/app/services/ai_service.py`、`src/backend/app/services/ranking_service.py`、`docs/交付物/design/` | AI 辅助评分 rubric 设计——经过李和马多轮对比验证；AI 提出权重调整方案A被马拒绝；AI 负责清空记录与重新评估功能的方案设计和编码实现；AI 提出历史记录保存方案B被马拒绝；AI 提出全局偏好软删除方案并完成实现 | 验证 AI 打分接口正确性；验证 SSE 流式推送；权重调整bug修复验证；清空记录与重新评估功能验证；历史记录保存功能验证；全局偏好软删除验证 | 85 |
| 杨子杰 | UX / Client Owner / QA / Delivery Owner | **HR 功能操作接口**：routes_sessions.py、routes_resumes.py、routes_archive.py、routes_feedback.py；**HR 复核工作台前端**（基于 hr-demo.html 增强，12 个功能）；**HR 操作设计**（11 个操作 + 结构化推翻面板）；**AI 协作记录**（6/6 类覆盖 + 14 条日志 + Prompt 快照）；**22 份 docs 文档整合填写**；**答辩大纲**；**仓库管理**；**导出 CSV 验证** | `src/backend/app/api/routes_sessions.py`、`src/backend/app/api/routes_resumes.py`、`src/backend/app/api/routes_archive.py`、`src/backend/app/api/routes_feedback.py`、`frontend/`、`docs/交付物/`（全部 22 份文档） | 8 条关键 AI 协作记录（与李共同 14 条）；拒绝/修改 7 条 AI 建议 | PRD Review（20 项差异→采纳 14 项）；dev_plan Review（14 项差异→采纳 12 项）；CSV 导出验证；12 个功能逐项检查 | 88 |

每个人必须补充 150-300 字个人说明：

---

### 李（150-300 字）

- **我负责的模块**：整体架构基础构建——从零搭建前后端项目骨架（FastAPI 五层架构 + React/Vite 前端）；开发测试框架——pytest 配置 + httpx 测试客户端 + 测试 fixtures；AI 流程核心算法——与马共同讨论打分维度、prompt 设计、并发策略；实验测试——Mock PDF 生成验证、API 并发性能测试、流式推送验证；JD 界面导入接口；前后端性能优化；前端界面最终调整优化。
- **我做出的关键判断**：前后端架构采用五层架构（api/db/models/repositories/services），职责清晰、可测试性强。AI 打分维度从 3 维度讨论后确认 4 维度（加入"实习"维度，区分校招和社招）。并发策略选择 Semaphore(5) + 429 指数退避重试，而非 Semaphore(10)——稳定优先于速度。前端最终采用 Vite + React + TypeScript 而非纯 HTML 增强——为后续迭代留空间。
- **我拒绝或修正过 AI 的什么建议**：AI 建议用 3 维度打分——我与马讨论后改为 4 维度（加入"实习"），因为 JD 中可能有实习要求，区分"工作经历"和"实习经历"对校招和社招有不同含义。AI 建议并发 10——我改为 5，因为 429 限流风险在实测中已验证（test_streaming.py 中 1 次 429 重试）。
- **我遇到的冲突或阻塞**：fpdf2 文字重叠和 xhtml2pdf 中文渲染失败——通过改用固定模板方案解决。API 并发测试中遇到 429 限流——通过实现指数退避重试解决。前后端架构搭建初期队友不熟悉 Python——通过提供完整的项目骨架和测试框架降低门槛。
- **我如何验证自己的结果**：并发性能测试——test_sorting.py（10 并发，20 份简历，15.86s，100% 成功率）和 test_streaming.py（5 并发，20 份简历，27.50s，100% 成功率，1 次 429 自动重试）。Mock PDF 生成——20 份简历全部生成成功，pypdf 提取全部无乱码。pytest 测试框架——conftest.py + fixtures 搭建完成，队友可直接使用。

---

### 马（150-300 字）

- **我负责的模块**：权重模块调研（综合榜+单维度榜）；粗排功能接口；AI打分prompt设计（4维度rubric）；SSE流式推送；数据库表结构；HR复筛卡片交互优化；原始简历查看功能；权重调整bug修复；清空记录与重新评估功能；历史记录保存功能。
- **我做出的关键判断**：综合榜+单维度榜双层排名设计；一次调用输出所有维度；SSE采用as_completed模式；选择在线预览方案；提出"修改锁定+未修改自适应"权重方案；复用已有session保存历史记录。
- **我拒绝或修正过 AI 的什么建议**：拒绝LangChain编排方案；拒绝实时LLM API；拒绝原始简历查看方案A和B；拒绝权重调整方案A；拒绝历史记录保存方案B。
- **我遇到的冲突或阻塞**：429并发限流→降低并发数+重试；Content-Disposition编码问题→RFC5987格式；权重溢出→修改锁定方案；历史记录丢失→复用session。
- **我如何验证自己的结果**：AI打分接口验证；SSE流式推送验证；权重调整验证；清空记录功能验证；历史记录保存功能验证。

---

### 杨子杰（150-300 字）

- **我负责的模块**：HR 功能操作接口——routes_sessions.py、routes_resumes.py、routes_archive.py、routes_feedback.py；HR 复核工作台前端（基于 hr-demo.html 增强，12 个功能）；HR 操作设计（11 个操作 + 结构化推翻面板）；AI 协作记录（6/6 类覆盖 + 8 条日志 + Prompt 快照）；22 份 docs 文档整合填写；答辩大纲；仓库管理；导出 CSV 验证。
- **我做出的关键判断**：推翻面板从空白 textarea → 结构化三步模板——这是整个系统最核心的设计决策。题目的核心是"HR 凭什么推翻 AI"，不能让 HR 凭感觉填个理由就完了。我设计了 6 类 AI 错误分类 + 逐维度对照 + 原文引用证据 + ≥20 字理由——让推翻从"形式化的留痕"变成"证据驱动的判断"。另一个关键判断是方案 D（效率+公平混合）——取 A 的列表驱动效率主干 + B 的结构化推翻公平兜底。
- **我拒绝或修正过 AI 的什么建议**：7 条 AI 建议被拒绝/修改——①方案 C 协作展开（偏离单人场景）；②模板理由推翻（留痕无意义）；③二态模型（需要待定缓冲）；④React/Vue 重写（边际收益为零）；⑤实时 LLM API（评审翻车风险）；⑥PRD 三段式追溯过度展开；⑦dev_plan 单维度榜降级。
- **我遇到的冲突或阻塞**：AI 第一版 HR 操作设计发散到 15 个操作（含协作层），需要大量精力逐项砍掉——我给了三条边界约束后 AI 精简到 11 个操作。PRD 和 dev_plan 与已有设计文档存在多处不一致——通过两次结构化 Review（20 项→14 项采纳，14 项→12 项采纳）逐项对齐。
- **我如何验证自己的结果**：CSV 导出验证（推翻记录完整性）；12 个功能逐项手动检查；PRD/dev_plan Review 的采纳/拒绝项逐条追溯。
