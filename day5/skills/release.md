# /release - 发布部署

## 触发方式

在 Agent 中输入 `/release`

## 功能说明

执行项目发布流程，包括测试验证、版本打标、代码推送。

## 项目环境

- **远程仓库**：GitLab（partner-gitlab.mioffice.cn）
- **后端测试**：pytest（`src/backend/tests/`）
- **前端测试**：Playwright（`src/frontend/e2e/`）

## 发布前检查清单

### 1. 代码检查
- [ ] 工作区干净 `git status`
- [ ] 所有变更已提交

### 2. 后端测试
```bash
cd src/backend && python -m pytest tests/ -v
```

测试文件清单：
- `test_health.py` - 健康检查
- `test_ranking.py` - 排名功能
- `test_weights_tags.py` - 权重标签
- `test_jd_delete.py` - JD 删除
- `test_jds_sessions.py` - JD 会话
- `test_pdf_upload.py` - PDF 上传
- `test_archive_*.py` - 归档相关
- `test_scoring_models.py` - 评分模型
- `test_sse_scoring.py` - SSE 评分

### 3. 前端测试
```bash
cd src/frontend && npx playwright test
```

测试文件清单：
- `home.spec.ts` - 首页测试
- `navigation.spec.ts` - 导航测试
- `workbench.spec.ts` - 工作台测试
- `archive.spec.ts` - 归档测试

### 4. 推送发布
```bash
git push origin main
git tag v<版本号>
git push origin v<版本号>
```

## 回滚方案

```bash
# 回滚到上一个版本
git revert HEAD
git push origin main

# 回滚到指定版本
git revert <commit-hash>
git push origin main
```
