# 端到端系统设计

| 模块 | 说明 |
|---|---|
| 用户端/前端 | **HR 使用的前端**：3 个页面——① AI 初筛进度页（progress.html）：SSE 流式接收 AI 分析结果，每完成一份实时新增一行，进度条实时更新，全部完成后可进入复核；② HR 复核工作台（index.html，核心页面）：排行榜列表（综合榜 + 4 个单维度榜）、权重滑块实时重算、筛选 tab（全部/待复核/已通过/已淘汰/待定）、内联展开（维度分数+AI依据）、详情弹窗（Modal 形式，点击候选人卡片弹出，右上角关闭按钮+背景遮罩关闭）、快捷操作按钮（通过/淘汰/待定/推翻/撤回，含选中状态颜色和成功提示）、批量确认、导出CSV；③ 历史记录页（history.html，P2）：已完成筛选的岗位列表。技术栈：纯 HTML/CSS/JS，基于 hr-demo.html（1173行）增强，CSS 变量主题色管理，EventSource 原生 SSE，fetch() REST 调用，localStorage 权重持久化。交互优化：候选人详情改为弹窗提升查看效率；归档按钮添加选中状态（候选-绿色系、待定-橙色系、淘汰-红色系）和成功提示（2秒自动消失）。 |
| 管理端/审核端 | **不适用**——本系统为单人 HR 场景。HR 复核工作台本身就是"管理端"——HR 在此完成全部复核、推翻、导出操作。操作人 operator 字段写死为"HR-张"。如需多 HR 场景需重构为协作方案（方案 C），但这不是当前 MVP 范围。 |
| 服务端/规则层 | **FastAPI 后端**：6 个路由模块——① resumes（简历导入：POST /api/jobs/:id/resumes）；② scoring（AI 打分：POST /api/jobs/:id/start-analysis 触发分析，GET /api/jobs/:id/analyze-stream SSE 流式推送）；③ review（复核/推翻/撤回/批量确认：POST /api/candidates/:id/review，POST /api/candidates/batch-review）；④ ranking（综合榜 + 单维度排行榜：GET /api/jobs/:id/ranking?weights=...）；⑤ export（导出 CSV：GET /api/jobs/:id/export）；⑥ feedback（反馈机制：POST /api/candidates/:id/feedback）。核心规则：综合分 = 学历×权重1 + 项目×权重2 + 实习×权重3 + 技能×权重4；权重可调但受限于 slider 范围（0~100% 且总和=100%）。AI 打分：4 维度 × 1-10 分 + reason + confidence + uncertainty + evidence（paragraph_type/quote/note）+ uncertainty_points + overall_summary。 |
| 数据层 | **SQLite 数据库**（单文件，零配置）：核心表——jobs（岗位信息 + JD 全文 + jd_requirements 结构化字段）、candidates（候选人基本信息 + resume_text 原始文本 + status 状态枚举）、ai_analyses（AI 分析结果 JSON：4 维度分数 + evidence + uncertainty + overall_verdict，与 candidate_id 一对一绑定）、reviews（复核操作记录：action 类型枚举 + override 字段 + error_types + challenged_dimensions + reason + operator + timestamp）、feedback_items（反馈库：HR 反馈 → AI 总结，≤10 条 FIFO）、audit_logs（全部操作日志：时间线，不可修改不可删除）。留痕原则：只追加，不修改，不删除——撤回操作不删除原记录，新增一条撤回留痕。 |
| AI 能力 | **AI 服务层（AIService 封装）**：输入 = JD 全文 + 简历原始文本（pypdf 提取）+ 全局反馈库内容（自动注入 prompt）；输出 = Pydantic 强制结构化的完整 JSON（4 维度 × score/reason/confidence/uncertainty/evidence + overall_verdict + uncertainty_points + overall_summary + model_version + generated_at）。MVP 阶段使用预计算模拟数据（seed_data.json），AI 打分接口定义完整（schemas.py），切换真实 AI 只需替换 `analyze()` 一个函数的实现。人工检查方式：AI 输出含段落类型标注（自我评价/项目经历/教育背景/工作经历/实习经历/其他）——HR 复核时可直接看到 AI 的依据来源是否可靠。评分 rubric 保证一致性：相同水平候选人得分相近。 |
| 日志与证据 | **audit_logs 表 + reviews 表**：记录所有操作——权重调整（前后值+时间）、通过/淘汰/待定（候选人+操作+时间+操作人）、推翻 AI（原 AI 判定+新判定+6 类错误类型多选+逐维度勾选+≥20 字理由+引用原文段落）、撤回（原操作保留+新增撤回记录+撤回理由+时间）、批量确认（涉及候选人列表+操作时间+撤销窗口）、导出（导出时间+导出范围+权重快照）、反馈（候选人+类型+HR 原因+AI 总结+时间）。每份简历保留完整操作链（如确认通过 → 撤回 → 推翻淘汰，三条记录全部保留）。 |
| 失败处理 | **空数据**：JD 为空 → 前端表单校验（必填字段标红），后端 Pydantic 校验拒绝请求。简历列表为空 → 前端显示空状态提示"还没有导入简历"。AI 分析无结果 → SSE analysis_error 事件通知前端，标记该简历分析失败。**冲突**：HR 推翻 AI 后又撤回 → 撤销链完整保留（推翻记录 + 撤回记录），状态回到待复核。**误判**：AI 高估关键词堆砌型候选人 → HR 通过结构化推翻面板改判，错误类型选择"关键词堆砌"→ 留痕。**超时**：AI API 超时 → 异步分析 + SSE 推送；单份失败不阻塞整体流程；前端显示"分析超时"标记。**重复提交**：HR 快速双击操作按钮 → 前端 debounce 300ms + 后端状态机校验（只允许从"待复核"状态发起操作）；批量确认有 2 秒撤销窗口。 |

## 数据流

```text
┌──────────────┐     ┌─────────────────┐     ┌──────────────────┐
│ 1.选择/新建JD │ ──→ │ 2.导入简历(文本) │ ──→ │ 3.AI 粗筛打分     │
│   (JD表单)    │     │   (粘贴+Mock)   │     │   (4维度+SSE推送) │
└──────────────┘     └─────────────────┘     └────────┬─────────┘
                                                      │
                          ┌───────────────────────────┘
                          ▼
┌──────────────────────────────────────────────────────────────┐
│ 4.HR 复核工作台（核心）                                        │
│                                                               │
│ 查看层          判断层                         输出层          │
│ ┌──────────┐  ┌──────────────────────┐  ┌──────────────┐    │
│ │ 展开详情 │  │ ✓ 通过 (Enter键)      │  │ 导出CSV       │    │
│ │ 三段式追溯│  │ ✗ 淘汰 (Backspace键) │  │ (含完整决策链) │    │
│ │ 单维度排 │  │ ⏸ 待定 (Space键)     │  └──────────────┘    │
│ │          │  │ 🔄 推翻 (结构化三步)  │                      │
│ │          │  │ ↩ 撤回 (时间衰减)     │                      │
│ │          │  │ ☑ 批量确认(仅AI=通过) │                      │
│ └──────────┘  └──────────────────────┘                      │
│                                                               │
│ 每步操作 → audits_logs (只追加，不修改，不删除)               │
└──────────────────────────────────────────────────────────────┘
      │
      ▼
┌──────────────┐
│ 5.反馈与留痕  │
│ 认可/不认可   │
│ → AI总结     │
│ → 反馈库(FIFO)│
│ → 注入下次筛 │
└──────────────┘
```

## 关键接口或伪接口

| 接口/动作 | 输入 | 输出 | 失败情况 | 负责人 |
|---|---|---|---|---|
| POST /api/jobs | {title, education_requirement, experience_requirement, skills_required[], skills_plus[], responsibilities, requirements} | {job_id, status: "draft"} | 必填字段缺失 → 422；JD 文本为空 → 400 | 马 |
| POST /api/jobs/:id/resumes | [{name, resume_text}] | [{candidate_id, name, status: "pending_analysis"}] | 简历文本为空 → 422；job_id 不存在 → 404 | 李/马 |
| GET /api/jobs/:id/analyze-stream | — (SSE 连接) | SSE事件流：candidate_analyzed / analysis_complete / analysis_error | AI API 超时 → analysis_error 事件；客户端断开 → 停止推送 | 马 |
| GET /api/jobs/:id/ranking?weights=15,35,20,30 | weights 查询参数 | [{candidate_id, name, dimensions:{...}, composite_score, ai_verdict, review_status}] | 权重参数格式错误 → 使用默认权重；job_id 不存在 → 404 | 马 |
| POST /api/candidates/:id/review | {action, operator, new_verdict?, error_types?[], challenged_dimensions?[], reason?} | {review_id, candidate_id, new_status, timestamp} | action 非法 → 422；当前状态不允许该操作 → 409；推翻理由 <20 字 → 422 | 马/杨 |
| POST /api/candidates/batch-review | {candidate_ids[], action: "confirm_pass", operator} | {reviewed_count, new_status, undo_window_seconds: 5} | 包含非 AI=通过 的候选人 → 422；批量数量为 0 → 400 | 马/杨 |
| POST /api/candidates/:id/undo | {reason?, operator} | {undo_id, original_review_id, timestamp} | 超过 5 分钟不可撤回 → 409；30s-5min 无理由 → 422 | 马/杨 |
| GET /api/jobs/:id/export | format=csv | CSV 文件（元信息 + 数据区） | job_id 不存在 → 404；无候选人数据 → 空 CSV 带表头 | 马/杨 |
| POST /api/candidates/:id/feedback | {type: "approve"/"disapprove", reason, operator} | {feedback_id, ai_summary} | 反馈类型非法 → 422；reason 为空 → 422 | 马/杨 |
| GET /api/sessions/:session_id/resumes/:resume_id/file | session_id, resume_id | PDF文件流（Content-Type: application/pdf） | session_id不存在→404；resume_id不存在→404；文件不存在→404 | 马 |
| DELETE /api/sessions/:session_id/scores | session_id | {deleted_count} | session_id不存在→404 | 马 |
| DELETE /api/sessions/:session_id/history | session_id | {deleted_count} | session_id不存在→404 | 马 |
| GET /api/jds/:jd_id/sessions | jd_id | [{session_id, created_at, ...}] | jd_id不存在→404 | 马 |
| GET /api/sessions/:session_id/insights | session_id | {scoring_overview, feedback_timeline, preferences, advice_feedback} | session_id不存在→404 | 李 |
| DELETE /api/feedback/preferences/:id | preference_id | {deleted: true} | preference_id不存在→404 | 马 |
