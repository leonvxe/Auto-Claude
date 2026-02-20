# Auto Claude 中文汉化指南

## 项目概述

- **项目为个人自用，github上原作者不考虑加入中文，所以自行汉化。**
- **Fork 来源**: [leonvxe/Auto-Claude](https://github.com/leonvxe/Auto-Claude)
- **原作者项目**: [AndyMik90/Auto-Claude](https://github.com/AndyMik90/Auto-Claude)
- **本地开发**: `d:\Develop\Python\Auto-Claude-develop`

本文档介绍 Auto Claude 项目的中文汉化工作，包括如何同步上游更新、参与汉化贡献以及汉化进度跟踪。
一些必须翻译的文件：
D:\Develop\Python\Auto-Claude-develop\apps\frontend\src\renderer\components\CompetitorAnalysisDialog.tsx 
D:\Develop\Python\Auto-Claude-develop\apps\frontend\src\renderer\components\task-detail\task-review\WorkspaceMessages.tsx
D:\Develop\Python\Auto-Claude-develop\apps\frontend\src\renderer\components\CompetitorAnalysisViewer.tsx
中的英文描述

## 目录结构

```
apps/frontend/src/shared/i18n/locales/
├── en/                    # 英文源文件（上游维护）
│   ├── common.json
│   ├── dialogs.json
│   ├── errors.json
│   ├── navigation.json
│   ├── onboarding.json
│   ├── settings.json
│   ├── tasks.json
│   ├── terminal.json
│   ├── gitlab.json
│   ├── taskReview.json
│   └── welcome.json
└── zh/                    # 中文翻译文件（本分支维护）
    ├── common.json
    ├── dialogs.json
    ├── errors.json
    ├── navigation.json
    ├── onboarding.json
    ├── settings.json
    ├── tasks.json
    ├── terminal.json
    ├── gitlab.json
    ├── taskReview.json
    └── welcome.json
```

## Git 工作流

### 仓库关系图解

```
原作者仓库 (AndyMik90/Auto-Claude) ← upstream
        ↓ 同步更新
本地仓库 (Auto-Claude-develop)
        ↓ 推送更改
您的仓库 (leonvxe/Auto-Claude) ← origin
```

### 分支策略

- **工作分支**: `i18n-zh` - 中文汉化分支（当前分支）
- **Fork 项目**: [leonvxe/Auto-Claude](https://github.com/leonvxe/Auto-Claude)
- **原作者项目**: [AndyMik90/Auto-Claude](https://github.com/AndyMik90/Auto-Claude)
- **远程仓库**: 
  - `origin`：您的 fork 仓库（用于推送）
  - `upstream`：原作者仓库（用于拉取更新）

### 简单记忆
- `origin` = 您的仓库（push 推送）
- `upstream` = 原作者仓库（fetch 拉取更新）

### 初始设置（首次使用）

```bash
# 1. 克隆 fork 仓库
git clone https://github.com/leonvxe/Auto-Claude.git
cd Auto-Claude

# 2. 添加原作者项目仓库作为 upstream
git remote add upstream https://github.com/AndyMik90/Auto-Claude.git

# 3. 验证 remote 配置
git remote -v
# 应显示:
# origin    https://github.com/leonvxe/Auto-Claude.git (fetch)
# origin    https://github.com/leonvxe/Auto-Claude.git (push)
# upstream  https://github.com/AndyMik90/Auto-Claude.git (fetch)
# upstream  https://github.com/AndyMik90/Auto-Claude.git (push)

# 4. 切换到汉化分支
git checkout i18n-zh
```

### 日常操作：修改汉化文件后推送到您的仓库

```bash
# 1. 查看修改了哪些文件
git status

# 2. 添加所有修改到暂存区
git add .

# 3. 提交更改（写上说明）
git commit -m "更新汉化翻译"

# 4. 推送到您的远程仓库
git push origin i18n-zh
```

### 日常操作：同步原作者的最新更新

```bash
# 1. 获取原作者最新代码, 合并到当前分支（原作者主分支是 develop）
cd "d:/Develop/Python/Auto-Claude-develop" && git fetch upstream && git merge upstream/develop

# 2. 如果有冲突，解决后再提交
# 冲突文件会有特殊标记，编辑解决后：
# git add <解决冲突的文件>
# git commit

# 3. 推送到您的仓库
git push origin i18n-zh
```

### 推送更新

```bash
# 推送到您的 fork 仓库
git push origin i18n-zh
```

### 向上游提交 PR（可选）

如果你希望将中文汉化合并到上游项目：

1. 在 GitHub 上创建 Pull Request
2. 从 `i18n-zh` 分支到 `upstream:master`
3. 提供清晰的 PR 描述

## 翻译文件说明

### 文件功能

| 文件 | 用途 | 优先级 |
|------|------|--------|
| `common.json` | 通用翻译（按钮、标签、错误信息等） | 高 |
| `navigation.json` | 导航菜单和侧边栏 | 高 |
| `settings.json` | 设置页面 | 高 |
| `tasks.json` | 任务相关功能 | 高 |
| `terminal.json` | 终端相关 | 中 |
| `onboarding.json` | 新用户引导 | 中 |
| `dialogs.json` | 各种对话框 | 中 |
| `gitlab.json` | GitLab 集成 | 低 |
| `taskReview.json` | 任务审核 | 低 |
| `errors.json` | 错误信息 | 高 |
| `welcome.json` | 欢迎页面 | 中 |

### 翻译规范

1. **保持键名一致**: JSON 的键必须与英文文件完全一致
2. **使用简体中文**: 采用简体中文翻译
3. **术语一致性**: 相同概念使用相同翻译
4. **占位符保留**: 如 `{{name}}` 等占位符必须保留
5. **格式一致**: 保持 JSON 格式正确

### 常用术语对照

| 英文 | 中文 |
|------|------|
| Task | 任务 |
| Agent | 智能体 |
| Terminal | 终端 |
| Roadmap | 路线图 |
| Kanban | 看板 |
| Insight | 见解 |
| Ideation | 创意 |
| Settings | 设置 |
| Project | 项目 |
| Repository | 仓库 |
| Branch | 分支 |
| Commit | 提交 |
| Pull Request / PR | 合并请求 / PR |
| Review | 审核 |
| Merge | 合并 |
| Workflow | 工作流 |

## 汉化进度

### 总体进度

| 状态 | 文件数 | 百分比 |
|------|--------|--------|
| ✅ 完全同步 | 11 | 100% |
| ⚠️ 需要更新 | 0 | 0% |
| 🔴 缺失 | 0 | 0% |

### 详细进度

| 文件 | 状态 | 缺失键 | 多余键 |
|------|------|--------|--------|
| `common.json` | ✅ 完全同步 | 0 | 0 |
| `errors.json` | ✅ 完全同步 | 0 | 0 |
| `welcome.json` | ✅ 完全同步 | 0 | 0 |
| `dialogs.json` | ✅ 完全同步 | 0 | 0 |
| `navigation.json` | ✅ 完全同步 | 0 | 0 |
| `onboarding.json` | ✅ 完全同步 | 0 | 0 |
| `settings.json` | ✅ 完全同步 | 0 | 0 |
| `tasks.json` | ✅ 完全同步 | 0 | 0 |
| `terminal.json` | ✅ 完全同步 | 0 | 0 |
| `gitlab.json` | ✅ 完全同步 | 0 | 0 |
| `taskReview.json` | ✅ 完全同步 | 0 | 0 |

### 快速检测

运行检测脚本查看最新进度：

```bash
node scripts/check-i18n-sync.js
```

## 开发指南

### 启用中文界面

1. 启动 Auto Claude 应用
2. 打开 Settings（设置）
3. 在 Language（语言）部分选择 "简体中文"
4. 界面将立即切换为中文

### 本地开发

```bash
# 启动前端开发服务器
cd apps/frontend
pnpm dev

# 在浏览器中打开应用并切换语言
```

### 代码位置

主要配置文件：

- `apps/frontend/src/shared/i18n/index.ts` - i18n 初始化
- `apps/frontend/src/shared/constants/i18n.ts` - 语言常量
- `apps/frontend/src/renderer/components/settings/LanguageSettings.tsx` - 语言选择器

## 贡献指南

### 如何贡献翻译

1. **同步最新代码**: `git fetch upstream && git merge upstream/master`
2. **检测进度**: `node scripts/check-i18n-sync.js`
3. **选择文件**: 根据检测报告选择需要更新的文件
4. **进行翻译**: 编辑 `apps/frontend/src/shared/i18n/locales/zh/*.json`
5. **验证格式**: `node scripts/check-i18n-sync.js`
6. **提交更改**: `git commit -am "feat: 更新 xx.json 翻译"`
7. **推送**: `git push origin i18n-zh`

### 提交信息规范

```
<type>: <subject>

type:
  feat     - 新增翻译
  fix      - 修复翻译错误
  sync     - 同步上游更新
  refactor - 重构翻译文件

subject:
  简短描述更改内容

示例:
  feat: 完成 dialogs.json 翻译
  fix: 修正 settings.json 术语错误
  sync: 同步上游 common.json 更新
```

### 代码审查要点

- [ ] JSON 格式正确，无语法错误
- [ ] 所有键名与英文文件一致
- [ ] 占位符（如 `{{name}}`）正确保留
- [ ] 术语翻译符合规范
- [ ] 运行 `node scripts/check-i18n-sync.js` 无错误

## 常见问题

### Q: 如何处理上游新增的翻译文件？

```bash
# 1. 同步上游
git fetch upstream
git merge upstream/master

# 2. 创建新的中文翻译文件
cp apps/frontend/src/shared/i18n/locales/en/newfile.json \
   apps/frontend/src/shared/i18n/locales/zh/newfile.json

# 3. 翻译文件内容
# 4. 验证
node scripts/check-i18n-sync.js
```

### Q: 翻译文件有冲突如何解决？

```bash
# 1. 合并时标记冲突
git merge upstream/master

# 2. 手动解决冲突
# 编辑冲突文件，保留需要的翻译

# 3. 标记解决
git add <resolved-files>
git commit
```

### Q: 如何回滚到之前的翻译版本？

```bash
# 查看历史
git log --oneline apps/frontend/src/shared/i18n/locales/zh/xxx.json

# 回滚到指定版本
git checkout <commit-hash> -- apps/frontend/src/shared/i18n/locales/zh/xxx.json
```

### Q: 检测脚本显示键缺失怎么办？

1. 查看检测报告，确定缺失的键
2. 打开对应的英文文件查找这些键
3. 在中文文件中添加翻译
4. 重新运行检测脚本验证

## 维护者

- **分支**: `i18n-zh`
- **Fork 仓库**: [leonvxe/Auto-Claude](https://github.com/leonvxe/Auto-Claude)
- **原作者项目**: [AndyMik90/Auto-Claude](https://github.com/AndyMik90/Auto-Claude)

## 更新日志

- 2025-02-20: 创建汉化分支，完成核心框架搭建
- 2025-02-20: common.json, errors.json, welcome.json 完全同步
- 2025-02-20: 创建同步检测脚本
- 2026-02-20: 完成所有 11 个翻译文件的汉化工作，达到 100% 同步
  - 新增: terminal.json, onboarding.json, gitlab.json, taskReview.json
  - 更新: dialogs.json, navigation.json, settings.json, tasks.json

## 许可证

本汉化工作遵循原项目的开源许可证。