# /commit - 提交规范

## 触发方式

在 Agent 中输入 `/commit`

## 功能说明

规范化 Git 提交信息，遵循 Conventional Commits 规范。

## 提交信息格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

## Type 类型

| 类型 | 说明 | 示例 |
|------|------|------|
| feat | 新功能 | feat(resume): 添加简历 PDF 上传 |
| fix | 修复 bug | fix(ranking): 修复排序算法错误 |
| docs | 文档更新 | docs: 更新 API 文档 |
| style | 代码格式（不影响功能） | style: 格式化 Python 代码 |
| refactor | 重构（非新功能非修复） | refactor(api): 重构路由结构 |
| test | 测试相关 | test: 添加排名功能测试 |
| chore | 构建/工具变更 | chore: 更新依赖版本 |

## Scope 范围

根据项目结构，常用 scope：

- `backend` - 后端变更
- `frontend` - 前端变更
- `api` - API 接口
- `db` - 数据库相关
- `resume` - 简历模块
- `jd` - 职位描述模块
- `ranking` - 排名模块
- `archive` - 归档模块
- `docs` - 文档变更

## 示例

```
feat(resume): 添加简历 PDF 解析功能

- 支持 pypdf 提取文本
- 自动识别候选人信息
- 集成到评分流程

Closes #123
```

## PR 描述模板

```markdown
## 变更类型
- [ ] 新功能
- [ ] Bug 修复
- [ ] 重构
- [ ] 文档更新

## 变更描述
简要描述本次变更内容

## 测试情况
- [ ] 后端测试通过
- [ ] 前端测试通过
- [ ] 手动验证完成

## 关联 Issue
Closes #
```
