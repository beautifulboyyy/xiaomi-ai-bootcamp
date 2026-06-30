# /version - 版本管理

## 触发方式

在 Agent 中输入 `/version`

## 功能说明

管理项目版本号，遵循语义化版本规范（Semantic Versioning）。

## 版本号规则

```
MAJOR.MINOR.PATCH
```

| 类型 | 说明 | 示例 |
|------|------|------|
| MAJOR | 不兼容的 API 变更 | 1.0.0 → 2.0.0 |
| MINOR | 向后兼容的功能新增 | 1.0.0 → 1.1.0 |
| PATCH | 向后兼容的问题修复 | 1.0.0 → 1.0.1 |

## 项目环境

- **远程仓库**：`https://partner-gitlab.mioffice.cn/nj-trainingcollege/miclassroomainative260622/group-3/team-9.git`
- **当前分支**：main
- **版本标签**：待创建

## 执行流程

1. 检查当前版本标签 `git tag -l`
2. 根据变更类型建议版本号
3. 生成 CHANGELOG 条目
4. 创建版本标签

## CHANGELOG 模板

```markdown
## [版本号] - YYYY-MM-DD

### Added
- 新增功能描述

### Changed
- 变更功能描述

### Fixed
- 修复问题描述
```
