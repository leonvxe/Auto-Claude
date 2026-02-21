# CLAUDE.md

此文件为 Claude Code 在处理此代码仓库时提供指导。
Auto Claude 是一个自主多代理编码框架，能够为你规划、构建和验证软件。这是一个 monorepo，包含 Python 后端（CLI + 代理逻辑）和 Electron/React 前端（桌面 UI）。

> **深度参考文档：** [ARCHITECTURE.md](shared_docs/ARCHITECTURE.md) | **前端贡献指南：** [apps/frontend/CONTRIBUTING.md](apps/frontend/CONTRIBUTING.md)

## 全局语言设定（严格执行）
**全局规则：本项目全程使用中文（简体）进行所有交流、代码注释、文档编写和日志输出。**

- 所有回复、解释、讨论必须使用中文
- 代码注释使用中文
- 提交信息使用中文
- 文档使用中文编写

## 产品概述

Auto Claude 是一个桌面应用程序（+ CLI），用户描述目标后，AI 代理自主处理规划、实施和 QA 验证。所有工作都在隔离的 git worktree 中进行，因此主分支保持安全。

**核心工作流：** 用户创建任务 → Spec 创建流水线评估复杂度并编写规格说明 → Planner 代理将其分解为子任务 → Coder 代理实施（可生成并行子代理subagent）→ QA 审查员验证 → QA 修复器解决问题 → 用户审查并合并。

**主要功能：**

- **自主任务（Autonomous Tasks）** — 多代理流水线（planner、coder、QA），端到端构建功能
- **看板（Kanban Board）** — 从规划到完成的可视化任务管理
- **代理终端（Agent Terminals）** — 最多 12 个并行的 AI 驱动终端，支持任务上下文注入
- **洞察（Insights）** — AI 聊天界面，用于探索和理解代码库
- **路线图（Roadmap）** — AI 辅助智能规划，生成战略性路线图
- **构思（Ideation）** — 发现改进、性能问题和安全漏洞
- **GitHub/GitLab 集成** — 导入 issues、AI 驱动调查、PR/MR 审查和创建
- **变更日志（Changelog）** — 根据已完成的任务生成发布说明
- **记忆系统（Memory System）** — 基于 Graphiti 的知识图谱，跨会话保留洞察
- **隔离工作区（Isolated Workspaces）** — 每次构建使用 Git worktree 隔离；AI 驱动的语义合并
- **灵活身份验证（Flexible Authentication）** — 使用 Claude Code 订阅（OAuth）或兼容 Anthropic 的 API profiles（如 Anthropic API、z.ai for GLM models）
- **多账户切换（Multi-Account Swapping）** — 注册多个 Claude 账户；当一个达到速率限制时，Auto Claude 自动切换到可用账户
- **跨平台（Cross-Platform）** — Windows、macOS 和 Linux 的原生桌面应用，支持自动更新

## 关键规则

**仅限 Claude Agent SDK** — 所有 AI 交互使用 `claude-agent-sdk`。绝不直接使用 `anthropic.Anthropic()`。始终从 `core.client` 使用 `create_client()`。

**必须使用 i18n** — 所有面向用户的前端文本必须使用 `react-i18next` 翻译 key。绝不在 JSX/TSX 中硬编码字符串。需在 `en/*.json` 和 `fr/*.json` 中添加 key。

**平台抽象** — 绝不直接使用 `process.platform`。从 `apps/frontend/src/main/platform/` 或 `apps/backend/core/platform/` 导入。CI 测试所有三个平台。

**不提供时间估算** — 绝不提供持续时间预测。改用基于优先级的排序。

**PR 目标分支** — 发送到 AndyMik90/Auto-Claude 的 PR 始终以 `develop` 分支为目标，而非 `main`。

**生产环境调试禁止使用 console.log** — 在 Electron 应用中，`console.log` 输出在打包/生产版本中不可见。使用 Sentry 进行生产环境错误跟踪和诊断。`console.log` 仅保留用于开发。

## 工作方式

**调查优先于推测** — 在提出根本原因之前，始终阅读实际代码。在形成任何假设之前，生成代理来 grep 和阅读相关源文件。在没有代码库证据的情况下绝不要猜测原因。

**为复杂任务生成代理** — 在处理复杂任务时，立即生成子代理/代理团队，而不是尝试在单个上下文窗口中处理所有事情。绝不要试图整体分析大型代码库或多个功能。

**仅做最小修复** — 在建议多组件解决方案之前，优先使用最简单的方法（例如，仅修改 prompt、单个保护子句）。如果用户要求 X，就实现 X — 不要捆绑他们未请求的额外修复。

## 已知陷阱

**Electron 路径解析** — 对于 Electron 应用中的错误修复，始终检查开发和生产版本之间的路径解析差异（`app.isPackaged`、`process.resourcesPath`）。在开发中有效的路径在 Electron 打包生产时经常会失效 — 验证两种上下文。

### 重置 PR 审查状态

要完全清除所有 PR 审查数据以便重新运行审查，请删除/重置 `.auto-claude/github/` 中的这三项：

1. `rm .auto-claude/github/pr/logs_*.json` — 审查日志文件
2. `rm .auto-claude/github/pr/review_*.json` — 审查结果文件
3. 将 `pr/index.json` 重置为 `{"reviews": [], "last_updated": null}`
4. 将 `bot_detection_state.json` 重置为 `{"reviewed_commits": {}}` — 这是守门员；不清除它，机器人检测器会跳过已见过的提交

## 项目结构

```
autonomous-coding/
├── apps/
│   ├── backend/                 # Python 后端/CLI — 所有代理逻辑
│   │   ├── core/                # client.py, auth.py, worktree.py, platform/
│   │   ├── security/            # 命令白名单、验证器、hooks
│   │   ├── agents/              # planner, coder, 会话管理
│   │   ├── qa/                  # reviewer, fixer, 循环, 标准
│   │   ├── spec/                # Spec 创建流水线
│   │   ├── cli/                 # CLI 命令（spec, build, workspace, QA）
│   │   ├── context/             # 任务上下文构建、语义搜索
│   │   ├── runners/             # 独立运行器（spec, roadmap, insights, github）
│   │   ├── services/            # 后台服务、恢复编排
│   │   ├── integrations/        # graphiti/, linear, github
│   │   ├── project/             # 项目分析、安全配置
│   │   ├── merge/               # 并行代理的意图感知语义合并
│   │   └── prompts/             # 代理系统 prompts（.md）
│   └── frontend/                # Electron 桌面 UI
│       └── src/
│           ├── main/            # Electron 主进程
│           │   ├── agent/       # 代理队列、进程、状态、事件
│           │   ├── claude-profile/ # 多配置文件凭证、token 刷新、使用量
│           │   ├── terminal/    # PTY 守护进程、生命周期、Claude 集成
│           │   ├── platform/    # 跨平台抽象
│           │   ├── ipc-handlers/# 40+ 按域划分的处理程序模块
│           │   ├── services/    # SDK 会话恢复、配置文件服务
│           │   └── changelog/   # Changelog 生成和格式化
│           ├── preload/         # Electron preload 脚本（electronAPI bridge）
│           ├── renderer/        # React UI
│           │   ├── components/  # UI 组件（onboarding, settings, task, terminal, github 等）
│           │   ├── stores/      # 24+ Zustand 状态存储
│           │   ├── contexts/    # React contexts (ViewStateContext)
│           │   ├── hooks/       # 自定义 hooks (useIpc, useTerminal 等)
│           │   ├── styles/      # CSS / Tailwind 样式
│           │   └── App.tsx      # 根组件
│           ├── shared/          # 共享类型、i18n、常量、工具
│           │   ├── i18n/locales/# en/*.json, fr/*.json
│           │   ├── constants/   # themes.ts 等
│           │   ├── types/       # 19+ 类型定义文件
│           │   └── utils/       # ANSI 清理器、shell 转义、提供程序检测
│           └── types/           # TypeScript 类型定义
├── guides/                      # 文档
├── tests/                       # 后端测试套件
└── scripts/                     # 构建和实用脚本
```

## 命令快速参考

### 安装
```bash
npm run install:all              # 从根目录安装所有依赖
# 或分别安装：
cd apps/backend && uv venv && uv pip install -r requirements.txt
cd apps/frontend && npm install
```

### 测试

| 技术栈 | 命令 | 工具 |
|-------|---------|------|
| 后端 | `apps/backend/.venv/bin/pytest tests/ -v` | pytest |
| 前端单元 | `cd apps/frontend && npm test` | Vitest |
| 前端 E2E | `cd apps/frontend && npm run test:e2e` | Playwright |
| 所有后端 | `npm run test:backend`（从根目录）| pytest |

### 发布
```bash
node scripts/bump-version.js patch|minor|major  # 升级版本
git push && gh pr create --base main             # PR 到 main 触发发布
```

完整发布流程请参阅 [RELEASE.md](RELEASE.md)。

## 后端开发

### Claude Agent SDK 使用

客户端：`apps/backend/core/client.py` — `create_client()` 返回配置好的 `ClaudeSDKClient`，包含安全 hooks、工具权限和 MCP 服务器集成。

模型和思考级别可由用户配置（通过 Electron UI 设置或 CLI 覆盖）。使用 `phase_config.py` 辅助函数来解析正确的值

### Agent Prompts (`apps/backend/prompts/`)

| Prompt | 用途 |
|--------|---------|
| planner.md | 包含子任务的实施计划 |
| coder.md / coder_recovery.md | 子任务实施 / 恢复 |
| qa_reviewer.md / qa_fixer.md | 验收验证 / 问题修复 |
| spec_gatherer/researcher/writer/critic.md | Spec 创建流水线 |
| complexity_assessor.md | 基于 AI 的复杂度评估 |

### Spec 目录结构

`.auto-claude/specs/XXX-name/` 中的每个 spec 包含：`spec.md`、`requirements.json`、`context.json`、`implementation_plan.json`、`qa_report.md`、`QA_FIX_REQUEST.md`

### 记忆系统（Graphiti）

`integrations/graphiti/` 中基于图的语义记忆。通过 Electron 应用的新手设置/设置 UI 配置（CLI 用户也可以在 `.env` 中设置 `GRAPHITI_ENABLED=true`）。详情请参阅 [ARCHITECTURE.md](shared_docs/ARCHITECTURE.md#memory-system)。

## 前端开发

### 技术栈

React 19、TypeScript (strict)、Electron 39、Zustand 5、Tailwind CSS v4、Radix UI、xterm.js 6、Vite 7、Vitest 4、Biome 2、Motion (Framer Motion)

### 路径别名 (tsconfig.json)

| 别名 | 映射到 |
|-------|---------|
| `@/*` | `src/renderer/*` |
| `@shared/*` | `src/shared/*` |
| `@preload/*` | `src/preload/*` |
| `@features/*` | `src/renderer/features/*` |
| `@components/*` | `src/renderer/shared/components/*` |
| `@hooks/*` | `src/renderer/shared/hooks/*` |
| `@lib/*` | `src/renderer/shared/lib/*` |

### 状态管理 (Zustand)

所有状态位于 `src/renderer/stores/`。关键存储：

- `project-store.ts` — 活跃项目、项目列表
- `task-store.ts` — 任务/specs 管理
- `terminal-store.ts` — 终端会话和状态
- `settings-store.ts` — 用户偏好
- `github/issues-store.ts`、`github/pr-review-store.ts` — GitHub 集成
- `insights-store.ts`、`roadmap-store.ts`、`kanban-settings-store.ts`

主进程也有存储：`src/main/project-store.ts`、`src/main/terminal-session-store.ts`

### 样式

- **Tailwind CSS v4** 配合 `@tailwindcss/postcss` 插件
- **7 种颜色主题**（Default、Dusk、Lime、Ocean、Retro、Neo + 更多）定义在 `src/shared/constants/themes.ts`
- 每个主题都有通过 CSS 自定义属性实现的亮/暗模式变体
- 工具：`clsx` + `tailwind-merge` 通过 `cn()` 辅助函数
- 组件变体：`class-variance-authority` (CVA)

### IPC 通信

主进程 ↔ 渲染进程通过 Electron IPC 通信：
- **处理程序：** `src/main/ipc-handlers/` — 按域组织（github, gitlab, ideation, context 等）
- **Preload：** `src/preload/` — 向渲染进程暴露安全 API
- 模式：渲染进程通过 `window.electronAPI.*` 调用，主进程在 IPC 处理程序模块中处理

### 代理管理 (`src/main/agent/`)

前端端到端管理代理生命周期：
- **`agent-queue.ts`** — 队列路由、优先级排序、spec 编号锁定
- **`agent-process.ts`** — 生成并管理代理子进程通信
- **`agent-state.ts`** — 跟踪运行中的代理状态和状态
- **`agent-events.ts`** — 代理生命周期事件和状态转换

### Claude 配置文件系统 (`src/main/claude-profile/`)

多配置文件凭证管理，用于在 Claude 账户之间切换：
- **`credential-utils.ts`** — OS 凭证存储（Keychain/Windows Credential Manager）
- **`token-refresh.ts`** — OAuth token 生命周期和自动刷新
- **`usage-monitor.ts`** — 每个配置文件的 API 使用跟踪和速率限制
- **`profile-scorer.ts`** — 按使用情况和可用性为配置文件评分

### 终端系统 (`src/main/terminal/`)

完整的基于 PTY 的终端集成：
- **`pty-daemon.ts`** / **`pty-manager.ts`** — 后台 PTY 进程管理
- **`terminal-lifecycle.ts`** — 会话创建、清理、事件处理
- **`claude-integration-handler.ts`** — 终端内的 Claude SDK 集成
- 渲染进程：xterm.js 6 配合 WebGL、fit、web-links、serialize 插件。存储：`terminal-store.ts`

## 代码质量

### 前端
- **Linting：** Biome（`npm run lint` / `npm run lint:fix`）
- **类型检查：** `npm run typecheck`（严格模式）
- **Pre-commit：** Husky + lint-staged 对暂存的 `.ts/.tsx/.js/.jsx/.json` 运行 Biome
- **测试：** Vitest + React Testing Library + jsdom

### 后端
- **Linting：** Ruff
- **测试：** pytest（`apps/backend/.venv/bin/pytest tests/ -v`）

## i18n 指南

所有前端 UI 文本使用 `react-i18next`。翻译文件：`apps/frontend/src/shared/i18n/locales/{en,fr}/*.json`

**命名空间：** `common`、`navigation`、`settings`、`dialogs`、`tasks`、`errors`、`onboarding`、`welcome`

```tsx
import { useTranslation } from 'react-i18next';
const { t } = useTranslation(['navigation', 'common']);

<span>{t('navigation:items.githubPRs')}</span>     // 正确
<span>GitHub PRs</span>                             // 错误

// 带插值：
<span>{t('errors:task.parseError', { error })}</span>
```

添加新 UI 文本时：在所有语言文件中添加 key，使用 `namespace:section.key` 格式。

## 跨平台

支持 Windows、macOS、Linux。CI 测试所有三个平台。

**平台模块：** `apps/frontend/src/main/platform/` 和 `apps/backend/core/platform/`

| 函数 | 用途 |
|----------|---------|
| `isWindows()` / `isMacOS()` / `isLinux()` | OS 检测 |
| `getPathDelimiter()` | `;`（Win）或 `:`（Unix）|
| `findExecutable(name)` | 跨平台可执行文件查找 |
| `requiresShell(command)` | `.cmd/.bat` shell 检测 |

绝不要硬编码路径。使用 `findExecutable()` 和 `joinPaths()`。扩展指南请参阅 [ARCHITECTURE.md](shared_docs/ARCHITECTURE.md#cross-platform-development)。

## E2E 测试

QA 代理可以通过 Chrome DevTools Protocol 与运行中的 Electron 应用交互：

1. 启动应用：`npm run dev:debug`（通过 Electron MCP 进行 AI 自验证的调试模式）
2. 在 `apps/backend/.env` 中设置 `ELECTRON_MCP_ENABLED=true`
3. 运行 QA：`python run.py --spec 001 --qa`

工具：`take_screenshot`、`click_by_text`、`fill_input`、`get_page_structure`、`send_keyboard_shortcut`、`eval`。完整功能请参阅 [ARCHITECTURE.md](shared_docs/ARCHITECTURE.md#end-to-end-testing)。

## 运行应用程序

```bash
# 仅 CLI
cd apps/backend && python run.py --spec 001

# 桌面应用
npm start          # 生产版本 + 运行
npm run dev        # 开发模式，支持 HMR
npm run dev:debug  # 调试模式，详细输出
npm run dev:mcp    # 用于 AI 调试的 Electron MCP 服务器

# 项目数据：.auto-claude/specs/ (gitignored)
```
