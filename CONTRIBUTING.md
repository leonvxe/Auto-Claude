<<<<<<< HEAD
# 为 Auto Claude 做贡献

感谢您有兴趣为 Auto Claude 做贡献! 本文档提供了为项目做贡献的指南和说明。

## 如何贡献

| 您想做什么 | 从哪里开始 |
|----------------------|----------------|
| Bug 修复和小���进 | 直接提交 PR |
| 新功能/架构变更 | 先在 [GitHub Discussion](https://github.com/AndyMik90/Auto-Claude/discussions) 发起讨论或在 [Discord](https://discord.com/channels/1448614759996854284/1451298184612548779) 询问 |
| 问题与设置帮助 | [Discord #setup-help](https://discord.com/channels/1448614759996854284/1451298184612548779) |

## AI 辅助贡献

我们欢迎使用 AI 工具(Claude、Codex、Copilot 等)构建的 PR —— 考虑到这个项目的定位,如果不欢迎反倒是奇怪的事。

话虽如此,我们看到过 AI 生成的 PR 引入了回归问题,因为贡献者没有验证代码实际做了什么。为了保持高质量,我们要求 AI 辅助的 PR 包含以下内容:

- **标记它** -- 在 PR 描述中提及 AI 辅助(PR 模板有相应部分)
- **说明您的测试程度** -- 未测试、轻度测试或完整测试
- **尽可能分享上下文** -- 提示词或会话日志有助于审阅者理解意图
- **确认您理解代码** -- 您应该能够描述 PR 做了什么以及底层代码如何工作

AI 辅助的 PR 与其他贡献一样经过相同的审查流程。透明度只是帮助审阅者知道在哪里更仔细地查看。

## 目录
=======
# Contributing to Auto Claude

Thank you for your interest in contributing to Auto Claude! This document provides guidelines and instructions for contributing to the project.

## How to Contribute

| What you want to do | Where to start |
|----------------------|----------------|
| Bug fixes & small improvements | Open a PR directly |
| New features / architecture changes | Start a [GitHub Discussion](https://github.com/AndyMik90/Auto-Claude/discussions) or ask in [Discord](https://discord.com/channels/1448614759996854284/1451298184612548779) first |
| Questions & setup help | [Discord #setup-help](https://discord.com/channels/1448614759996854284/1451298184612548779) |

## AI-Assisted Contributions

PRs built with AI tools (Claude, Codex, Copilot, etc.) are welcome here -- given what this project does, it would be odd if they weren't.

That said, we've seen AI-generated PRs that introduce regressions because the contributor didn't verify what the code actually does. To keep quality high, we ask that AI-assisted PRs include the following:

- **Flag it** -- mention AI assistance in the PR description (the PR template has a section for this)
- **State your testing level** -- untested, lightly tested, or fully tested
- **Share context if you can** -- prompts or session logs help reviewers understand intent
- **Confirm you understand the code** -- you should be able to describe what the PR does and how the underlying code works

AI-assisted PRs go through the same review process as any other contribution. Transparency just helps reviewers know where to look more carefully.

## Table of Contents
>>>>>>> upstream/develop

- [How to Contribute](#how-to-contribute)
- [AI-Assisted Contributions](#ai-assisted-contributions)
- [Contributor License Agreement (CLA)](#contributor-license-agreement-cla)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Development Setup](#development-setup)
- [Pre-commit Hooks](#pre-commit-hooks)
- [Code Style](#code-style)
- [Testing](#testing)
- [Continuous Integration](#continuous-integration)
- [Git Workflow](#git-workflow)
  - [Working with Forks](#working-with-forks)
  - [Branch Overview](#branch-overview)
  - [Main Branches](#main-branches)
  - [Supporting Branches](#supporting-branches)
  - [Branch Naming](#branch-naming)
  - [Where to Branch From](#where-to-branch-from)
  - [Pull Request Targets](#pull-request-targets)
  - [Release Process](#release-process-maintainers)
  - [Commit Messages](#commit-messages)
  - [PR Hygiene](#pr-hygiene)
- [Pull Request Process](#pull-request-process)
- [Issue Reporting](#issue-reporting)
- [Architecture Overview](#architecture-overview)

<<<<<<< HEAD
## 贡献者许可协议 (CLA)

所有贡献者在接受贡献之前必须签署我们的贡献者许可协议 (CLA)。

### 为什么我们需要 CLA

Auto Claude 目前采用 AGPL-3.0 许可证。CLA 确保项目在未来引入其他许可选项(如商业/企业许可证)时具有适当的许可灵活性。

您保留对贡献的完整版权所有权。

### 如何签署

1. 打开 Pull Request
2. CLA bot 会自动评论并给出说明
3. 在 PR 中评论:`I have read the CLA Document and I hereby sign the CLA`
4. 完成 - 您只需签署一次,适用于所有未来的贡献

完整 CLA 请参阅:[CLA.md](CLA.md)

## 前置要求

在贡献之前,请确保已安装以下内容:

- **Python 3.12+** - 用于后端框架
- **Node.js 24+** - 用于 Electron 前端
- **npm 10+** - 前端包管理器(随 Node.js 一起提供)
- **uv**(推荐)或 **pip** - Python 包管理器
- **CMake** - 构建原生依赖所需(例如 LadybugDB)
- **Git** - 版本控制

### 安装 Python 3.12
=======
## Contributor License Agreement (CLA)

All contributors must sign our Contributor License Agreement (CLA) before contributions can be accepted.

### Why We Require a CLA

Auto Claude is currently licensed under AGPL-3.0. The CLA ensures the project has proper licensing flexibility should we introduce additional licensing options (such as commercial/enterprise licenses) in the future.

You retain full copyright ownership of your contributions.

### How to Sign

1. Open a Pull Request
2. The CLA bot will automatically comment with instructions
3. Comment on the PR with: `I have read the CLA Document and I hereby sign the CLA`
4. Done - you only need to sign once, and it applies to all future contributions

Read the full CLA here: [CLA.md](CLA.md)

## Prerequisites

Before contributing, ensure you have the following installed:

- **Python 3.12+** - For the backend framework
- **Node.js 24+** - For the Electron frontend
- **npm 10+** - Package manager for the frontend (comes with Node.js)
- **uv** (recommended) or **pip** - Python package manager
- **CMake** - Required for building native dependencies (e.g., LadybugDB)
- **Git** - Version control

### Installing Python 3.12
>>>>>>> upstream/develop

**Windows:**
```bash
winget install Python.Python.3.12
```

**macOS:**
```bash
brew install python@3.12
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt install python3.12 python3.12-venv
```

**Linux (Fedora):**
```bash
sudo dnf install python3.12
```

<<<<<<< HEAD
### 安装 Node.js 24+
=======
### Installing Node.js 24+
>>>>>>> upstream/develop

**Windows:**
```bash
winget install OpenJS.NodeJS.LTS
```

**macOS:**
```bash
brew install node@24
```

**Linux (Ubuntu/Debian):**
```bash
curl -fsSL https://deb.nodesource.com/setup_24.x | sudo -E bash -
sudo apt install -y nodejs
```

**Linux (Fedora):**
```bash
sudo dnf install nodejs npm
```

<<<<<<< HEAD
### 安装 CMake
=======
### Installing CMake
>>>>>>> upstream/develop

**Windows:**
```bash
winget install Kitware.CMake
```

**macOS:**
```bash
brew install cmake
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt install cmake
```

**Linux (Fedora):**
```bash
sudo dnf install cmake
```

<<<<<<< HEAD
## 快速开始

最快的入门方式:

```bash
# 克隆仓库
git clone https://github.com/AndyMik90/Auto-Claude.git
cd Auto-Claude

# 安装所有依赖(跨平台)
npm run install:all

# 以开发模式运行
npm run dev

# 或构建并运行生产版本
npm start
```

## 开发设置

项目由两个主要组件组成:

1. **Python 后端** (`apps/backend/`) - 核心自主编码框架
2. **Electron 前端** (`apps/frontend/`) - 桌面 UI

从仓库根目录,两个命令处理一切:

```bash
# 安装所有依赖(Python 后端 + Electron 前端)
npm run install:all

# 启动开发模式(热重载)
npm run dev
```

`npm run install:all` 自动:
- 检测系统上的 Python 3.12+
- 创建虚拟环境(`apps/backend/.venv`)
- 安装后端运行时和测试依赖
- 复制 `.env.example` 为 `.env`(如果尚不存在)
- 安装前端 npm 依赖

安装后,在 `apps/backend/.env` 中配置您的凭据:
```bash
# 获取 Claude Code OAuth 令牌
claude setup-token

# 然后编辑 apps/backend/.env 填入您的令牌和其他提供商密钥
```

### 其他有用命令

```bash
npm start              # 构建并运行生产版本
npm run build          # 为生产构建前端
npm run package        # 打包用于分发
npm run test:backend   # 运行 Python 测试
```

<details>
<summary><b>Windows 用户:</b> 如果安装失败并出现 node-gyp 错误,点击此处</summary>

Auto Claude 会自动为 Windows 下载预构建二进制文件。如果您的 Electron 版本还没有预构建版本,您需要 Visual Studio 构建工具:

1. 下载 [Visual Studio Build Tools 2022](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
2. 选择"使用 C++ 的桌面开发"工作负载
3. 在"单个组件"中添加"MSVC v143 - VS 2022 C++ x64/x86 Spectre 缓解库"
4. 重启终端并再次运行 `npm install`

</details>

> **注意:** 对于正常使用,我们建议从 [GitHub Releases](https://github.com/AndyMik90/Auto-Claude/releases) 下载预构建版本。从源代码运行主要面向贡献者和测试未发布功能的用户。

## Pre-commit 钩子

我们使用 [pre-commit](https://pre-commit.com/) 在每次提交前运行代码检查和格式化检查。这确保了整个项目的代码质量和一致性。

### 设置

```bash
# 安装 pre-commit
pip install pre-commit

# 安装 git 钩子(克隆后运行一次)
pre-commit install
```

### 提交时运行的内容

提交时,以下检查会自动运行:

| 检查 | 范围 | 描述 |
|-------|-------|-------------|
| **ruff** | `apps/backend/` | Python 代码检查器,带自动修复 |
| **ruff-format** | `apps/backend/` | Python 代码格式化 |
| **eslint** | `apps/frontend/` | TypeScript/React 代码检查 |
| **typecheck** | `apps/frontend/` | TypeScript 类型检查 |
| **trailing-whitespace** | 所有文件 | 删除尾随空格 |
| **end-of-file-fixer** | 所有文件 | 确保文件以换行符结尾 |
| **check-yaml** | 所有文件 | 验证 YAML 语法 |
| **check-added-large-files** | 所有文件 | 防止大文件提交 |

### 手动运行

```bash
# 对所有文件运行所有检查
pre-commit run --all-files

# 运行特定钩子
pre-commit run ruff --all-files

# 暂时跳过钩子(不推荐)
git commit --no-verify -m "message"
```

### 如果检查失败

1. **Ruff 自动修复**: 某些问题会自动修复。暂存更改并再次提交。
2. **ESLint 错误**: 修复代码中报告的问题。
3. **类型错误**: 在提交前解决 TypeScript 类型问题。

## 代码风格

### Python

- 遵循 PEP 8 风格指南
- 为函数签名使用类型提示
- 为公共函数和类使用文档字符串
- 保持函数专注,尽可能在 50 行以内
- 使用有意义的变量和函数名

```python
# 好的
=======
## Quick Start

The fastest way to get started:

```bash
# Clone the repository
git clone https://github.com/AndyMik90/Auto-Claude.git
cd Auto-Claude

# Install all dependencies (cross-platform)
npm run install:all

# Run in development mode
npm run dev

# Or build and run production
npm start
```

## Development Setup

The project consists of two main components:

1. **Python Backend** (`apps/backend/`) - The core autonomous coding framework
2. **Electron Frontend** (`apps/frontend/`) - Desktop UI

From the repository root, two commands handle everything:

```bash
# Install all dependencies (Python backend + Electron frontend)
npm run install:all

# Start development mode (hot reload)
npm run dev
```

`npm run install:all` automatically:
- Detects Python 3.12+ on your system
- Creates a virtual environment (`apps/backend/.venv`)
- Installs backend runtime and test dependencies
- Copies `.env.example` to `.env` (if not already present)
- Installs frontend npm dependencies

After install, configure your credentials in `apps/backend/.env`:
```bash
# Get your Claude Code OAuth token
claude setup-token

# Then edit apps/backend/.env with your token and any other provider keys
```

### Other Useful Commands

```bash
npm start              # Build and run production
npm run build          # Build frontend for production
npm run package        # Package for distribution
npm run test:backend   # Run Python tests
```

<details>
<summary><b>Windows users:</b> If installation fails with node-gyp errors, click here</summary>

Auto Claude automatically downloads prebuilt binaries for Windows. If prebuilts aren't available for your Electron version yet, you'll need Visual Studio Build Tools:

1. Download [Visual Studio Build Tools 2022](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
2. Select "Desktop development with C++" workload
3. In "Individual Components", add "MSVC v143 - VS 2022 C++ x64/x86 Spectre-mitigated libs"
4. Restart terminal and run `npm install` again

</details>

> **Note:** For regular usage, we recommend downloading the pre-built releases from [GitHub Releases](https://github.com/AndyMik90/Auto-Claude/releases). Running from source is primarily for contributors and those testing unreleased features.

## Pre-commit Hooks

We use [pre-commit](https://pre-commit.com/) to run linting and formatting checks before each commit. This ensures code quality and consistency across the project.

### Setup

```bash
# Install pre-commit
pip install pre-commit

# Install the git hooks (run once after cloning)
pre-commit install
```

### What Runs on Commit

When you commit, the following checks run automatically:

| Check | Scope | Description |
|-------|-------|-------------|
| **ruff** | `apps/backend/` | Python linter with auto-fix |
| **ruff-format** | `apps/backend/` | Python code formatter |
| **eslint** | `apps/frontend/` | TypeScript/React linter |
| **typecheck** | `apps/frontend/` | TypeScript type checking |
| **trailing-whitespace** | All files | Removes trailing whitespace |
| **end-of-file-fixer** | All files | Ensures files end with newline |
| **check-yaml** | All files | Validates YAML syntax |
| **check-added-large-files** | All files | Prevents large file commits |

### Running Manually

```bash
# Run all checks on all files
pre-commit run --all-files

# Run a specific hook
pre-commit run ruff --all-files

# Skip hooks temporarily (not recommended)
git commit --no-verify -m "message"
```

### If a Check Fails

1. **Ruff auto-fixes**: Some issues are fixed automatically. Stage the changes and commit again.
2. **ESLint errors**: Fix the reported issues in your code.
3. **Type errors**: Resolve TypeScript type issues before committing.

## Code Style

### Python

- Follow PEP 8 style guidelines
- Use type hints for function signatures
- Use docstrings for public functions and classes
- Keep functions focused and under 50 lines when possible
- Use meaningful variable and function names

```python
# Good
>>>>>>> upstream/develop
def get_next_chunk(spec_dir: Path) -> dict | None:
    """
    Find the next pending chunk in the implementation plan.

    Args:
        spec_dir: Path to the spec directory

    Returns:
        The next chunk dict or None if all chunks are complete
    """
    ...

<<<<<<< HEAD
# 避免
=======
# Avoid
>>>>>>> upstream/develop
def gnc(sd):
    ...
```

### TypeScript/React

<<<<<<< HEAD
- 使用 TypeScript 严格模式
- 遵循 `apps/frontend/src/` 中现有的组件模式
- 使用带 hooks 的函数组件
- 优先使用命名导出而非默认导出
- 使用 `src/renderer/components/ui/` 中的 UI 组件
=======
- Use TypeScript strict mode
- Follow the existing component patterns in `apps/frontend/src/`
- Use functional components with hooks
- Prefer named exports over default exports
- Use the UI components from `src/renderer/components/ui/`
>>>>>>> upstream/develop

```typescript
// Good
export function TaskCard({ task, onEdit }: TaskCardProps) {
  const [isEditing, setIsEditing] = useState(false);
  ...
}

// Avoid
export default function(props) {
  ...
}
```

<<<<<<< HEAD
### 通用

- 无尾随空格
- TypeScript/JSON 使用 2 空格缩进,Python 使用 4 空格
- 文件以换行符结尾
- 实际上保持行长度在 100 字符以内

### 文件编码 (Python)

**始终为文本文件操作指定 `encoding="utf-8"`** 以确保 Windows 兼容性。

Windows Python 默认使用 `cp1252` 编码而非 UTF-8,会导致以下错误:
- Emoji (🚀, ✅, ❌)
- 国际字符 (ñ, é, 中文, العربية)
- 特殊符号 (™, ©, ®)

**应该:**

```python
# 读取文件
with open(path, encoding="utf-8") as f:
    content = f.read()

# 写入文件
with open(path, "w", encoding="utf-8") as f:
    f.write(content)

# Path 方法
=======
### General

- No trailing whitespace
- Use 2 spaces for indentation in TypeScript/JSON, 4 spaces in Python
- End files with a newline
- Keep line length under 100 characters when practical

### File Encoding (Python)

**Always specify `encoding="utf-8"` for text file operations** to ensure Windows compatibility.

Windows Python defaults to `cp1252` encoding instead of UTF-8, causing errors with:
- Emoji (🚀, ✅, ❌)
- International characters (ñ, é, 中文, العربية)
- Special symbols (™, ©, ®)

**DO:**

```python
# Reading files
with open(path, encoding="utf-8") as f:
    content = f.read()

# Writing files
with open(path, "w", encoding="utf-8") as f:
    f.write(content)

# Path methods
>>>>>>> upstream/develop
from pathlib import Path
content = Path(file).read_text(encoding="utf-8")
Path(file).write_text(content, encoding="utf-8")

<<<<<<< HEAD
# JSON 文件 - 读取
=======
# JSON files - reading
>>>>>>> upstream/develop
import json
with open(path, encoding="utf-8") as f:
    data = json.load(f)

<<<<<<< HEAD
# JSON 文件 - 写入
=======
# JSON files - writing
>>>>>>> upstream/develop
with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
```

<<<<<<< HEAD
**不应该:**

```python
# 错误 - 平台相关编码
with open(path) as f:
    content = f.read()

# 错误 - 不带编码的 Path 方法
content = Path(file).read_text()

# 错误 - json.dump 上的 encoding (应该在 open 上!)
json.dump(data, f, encoding="utf-8")  # ERROR
```

**二进制文件 - 不需要编码:**

```python
with open(path, "rb") as f:  # 正确
    data = f.read()
```

我们的 pre-commit 钩子会自动检查缺失的编码参数。请参阅 [PR #782](https://github.com/AndyMik90/Auto-Claude/pull/782) 了解全面的编码修复,以及 [guides/windows-development.md](guides/windows-development.md) 获取 Windows 特定的开发指南。

## 测试

### Python 测试

```bash
# 运行所有测试(从仓库根目录)
npm run test:backend

# 或手动使用 pytest
=======
**DON'T:**

```python
# Wrong - platform-dependent encoding
with open(path) as f:
    content = f.read()

# Wrong - Path methods without encoding
content = Path(file).read_text()

# Wrong - encoding on json.dump (not open!)
json.dump(data, f, encoding="utf-8")  # ERROR
```

**Binary files - NO encoding:**

```python
with open(path, "rb") as f:  # Correct
    data = f.read()
```

Our pre-commit hooks automatically check for missing encoding parameters. See [PR #782](https://github.com/AndyMik90/Auto-Claude/pull/782) for the comprehensive encoding fix and [guides/windows-development.md](guides/windows-development.md) for Windows-specific development guidance.

## Testing

### Python Tests

```bash
# Run all tests (from repository root)
npm run test:backend

# Or manually with pytest
>>>>>>> upstream/develop
cd apps/backend
.venv/Scripts/pytest.exe ../tests -v          # Windows
.venv/bin/pytest ../tests -v                   # macOS/Linux

<<<<<<< HEAD
# 运行特定测试文件
npm run test:backend -- tests/test_security.py -v

# 运行特定测试
npm run test:backend -- tests/test_security.py::test_bash_command_validation -v

# 跳过慢速测试
npm run test:backend -- -m "not slow"

# 运行覆盖率测试
pytest tests/ --cov=apps/backend --cov-report=html
```

测试配置在 `tests/pytest.ini` 中。

### 前端测试
=======
# Run a specific test file
npm run test:backend -- tests/test_security.py -v

# Run a specific test
npm run test:backend -- tests/test_security.py::test_bash_command_validation -v

# Skip slow tests
npm run test:backend -- -m "not slow"

# Run with coverage
pytest tests/ --cov=apps/backend --cov-report=html
```

Test configuration is in `tests/pytest.ini`.

### Frontend Tests
>>>>>>> upstream/develop

```bash
cd apps/frontend

<<<<<<< HEAD
# 运行单元测试
npm test

# 以监听模式运行测试
npm run test:watch

# 运行覆盖率测试
npm run test:coverage

# 运行 E2E 测试(需要构建应用)
npm run build
npm run test:e2e

# 运行代码检查
npm run lint

# 运行类型检查
npm run typecheck
```

### 测试 Requirements

提交 PR 之前:

1. **所有现有测试必须通过**
2. **新功能应包含测试**
3. **Bug 修复应包含回归测试**
4. **测试覆盖率不应显著下降**

## 持续集成

所有拉取请求和推送到 `main` 都会通过 GitHub Actions 触发自动化 CI 检查。

### 工作流

| 工作流 | 触发条件 | 检查内容 |
|----------|---------|----------------|
| **CI** | 推送到 `main`, PR | Python 测试 (3.11 & 3.12), 前端测试 |
| **Lint** | 推送到 `main`, PR | Ruff (Python), ESLint + TypeScript (前端) |

### PR 要求

PR 合并之前:

1. 所有 CI 检查必须通过(绿色对勾)
2. Python 测试在 Python 3.11 和 3.12 上都通过
3. 前端测试通过
4. 代码检查通过(无 ruff 或 eslint 错误)
5. TypeScript 类型检查通过

### 本地运行 CI 检查
=======
# Run unit tests
npm test

# Run tests in watch mode
npm run test:watch

# Run with coverage
npm run test:coverage

# Run E2E tests (requires built app)
npm run build
npm run test:e2e

# Run linting
npm run lint

# Run type checking
npm run typecheck
```

### Testing Requirements

Before submitting a PR:

1. **All existing tests must pass**
2. **New features should include tests**
3. **Bug fixes should include a regression test**
4. **Test coverage should not decrease significantly**

## Continuous Integration

All pull requests and pushes to `main` trigger automated CI checks via GitHub Actions.

### Workflows

| Workflow | Trigger | What it checks |
|----------|---------|----------------|
| **CI** | Push to `main`, PRs | Python tests (3.11 & 3.12), Frontend tests |
| **Lint** | Push to `main`, PRs | Ruff (Python), ESLint + TypeScript (Frontend) |

### PR Requirements

Before a PR can be merged:

1. All CI checks must pass (green checkmarks)
2. Python tests pass on both Python 3.11 and 3.12
3. Frontend tests pass
4. Linting passes (no ruff or eslint errors)
5. TypeScript type checking passes

### Running CI Checks Locally
>>>>>>> upstream/develop

```bash
# Python tests
cd apps/backend
source .venv/bin/activate
pytest ../../tests/ -v

<<<<<<< HEAD
# 前端 tests
=======
# Frontend tests
>>>>>>> upstream/develop
cd apps/frontend
npm test
npm run lint
npm run typecheck
```

<<<<<<< HEAD
## Git 工作流

我们使用 **Git Flow** 分支策略来管理发布和并行开发。

### 使用 Fork

在为 Auto Claude 做贡献时,您通常会先 fork 仓库。正确的 fork 配置对于避免同步问题至关重要。

#### 初始 Fork 设置

```bash
# 1. 在 GitHub 上 Fork(点击仓库页面上的 Fork 按钮)

# 2. 克隆您的 fork(而非原始仓库)
git clone https://github.com/YOUR-USERNAME/Auto-Claude.git
cd Auto-Claude

# 3. 验证您的远程指向您的 fork
git remote -v
# 应显示:
# origin  https://github.com/YOUR-USERNAME/Auto-Claude.git (fetch)
# origin  https://github.com/YOUR-USERNAME/Auto-Claude.git (push)

# 4. 添加 upstream 远程以与原始仓库同步
git remote add upstream https://github.com/AndyMik90/Auto-Claude.git
```

#### 保持 Fork 更新

```bash
# 从 upstream 获取最新更改
git fetch upstream

# 将您的 develop 分支与 upstream 同步
=======
## Git Workflow

We use a **Git Flow** branching strategy to manage releases and parallel development.

### Working with Forks

When contributing to Auto Claude, you'll typically fork the repository first. Proper fork configuration is essential to avoid sync issues.

#### Initial Fork Setup

```bash
# 1. Fork on GitHub (click the Fork button on the repo page)

# 2. Clone YOUR fork (not the original repo)
git clone https://github.com/YOUR-USERNAME/Auto-Claude.git
cd Auto-Claude

# 3. Verify your remotes point to YOUR fork
git remote -v
# Should show:
# origin  https://github.com/YOUR-USERNAME/Auto-Claude.git (fetch)
# origin  https://github.com/YOUR-USERNAME/Auto-Claude.git (push)

# 4. Add upstream remote to sync with the original repo
git remote add upstream https://github.com/AndyMik90/Auto-Claude.git
```

#### Keeping Your Fork Updated

```bash
# Fetch latest changes from upstream
git fetch upstream

# Sync your develop branch with upstream
>>>>>>> upstream/develop
git checkout develop
git merge upstream/develop
git push origin develop
```

<<<<<<< HEAD
#### 将 Fork 转换为独立仓库

> ⚠️ **常见问题:** 在将 fork 设为独立仓库后(例如,在 GitHub 上与原始仓库断开连接),您的本地 git 配置可能仍引用原始 fork 仓库,导致推送/拉取问题。

如果您将 fork 转换为独立仓库:

```bash
# 1. 更新 origin 指向您的独立仓库
git remote set-url origin https://github.com/YOUR-USERNAME/Your-Standalone-Repo.git

# 2. 删除 upstream 远程(不再适用)
git remote remove upstream

# 3. 验证您的配置
git remote -v
# 应仅显示您的独立仓库作为 origin

# 4. 如需要,更新默认分支跟踪
=======
#### Converting a Fork to Standalone

> ⚠️ **Common Issue:** After making a fork standalone (e.g., disconnecting from the original repo on GitHub), your local git configuration may still reference the original forked repository, causing push/pull issues.

If you convert your fork to a standalone repository:

```bash
# 1. Update origin to point to your standalone repo
git remote set-url origin https://github.com/YOUR-USERNAME/Your-Standalone-Repo.git

# 2. Remove the upstream remote (no longer applicable)
git remote remove upstream

# 3. Verify your configuration
git remote -v
# Should only show your standalone repo as origin

# 4. Update your default branch tracking if needed
>>>>>>> upstream/develop
git branch --set-upstream-to=origin/main main
git branch --set-upstream-to=origin/develop develop
```

<<<<<<< HEAD
#### Fork 问题故障排除

| 问题 | 原因 | 解决方案 |
|---------|-------|----------|
| 推送时 `Permission denied` | Origin 指向 upstream 仓库 | `git remote set-url origin <your-fork-url>` |
| `Repository not found` | Fork 被删除或设为独立 | 更新远程 URL 为当前仓库位置 |
| 无法推送到 develop | 本地分支跟踪错误的远程 | `git branch --set-upstream-to=origin/develop` |
| 提交显示错误作者 | Git 配置未设置 | `git config user.email "you@example.com"` |

### 分支概览

```
main (稳定)            ← 仅发布、测试过的代码(带标签版本)
  │
develop                ← 集成分支 - 所有 PR 先合并到这里
=======
#### Troubleshooting Fork Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| `Permission denied` on push | Origin points to upstream repo | `git remote set-url origin <your-fork-url>` |
| `Repository not found` | Fork was deleted or made standalone | Update remote URL to current repo location |
| Can't push to develop | Local branch tracks wrong remote | `git branch --set-upstream-to=origin/develop` |
| Commits show wrong author | Git config not set | `git config user.email "you@example.com"` |

### Branch Overview

```
main (stable)          ← Only released, tested code (tagged versions)
  │
develop                ← Integration branch - all PRs merge here first
>>>>>>> upstream/develop
  │
├── feature/xxx        ← New features
├── fix/xxx            ← Bug fixes
├── release/vX.Y.Z     ← Release preparation
└── hotfix/xxx         ← Emergency production fixes
```

<<<<<<< HEAD
### 主分支

| 分支 | 用途 | 受保护 |
|--------|---------|-----------|
| `main` | 生产就绪代码。仅接收来自 `release/*` 或 `hotfix/*` 分支的合并。每次合并都会打标签(v2.7.0, v2.8.0 等) | ✅ 是 |
| `develop` | 集成分支,所有功能和修复在此合并。这是所有 PR 的默认目标。 | ✅ 是 |

### 辅助分支

| 分支类型 | 从何分支 | 合并到 | 用途 |
|-------------|-------------|----------|---------|
| `feature/*` | `develop` | `develop` | 新功能和增强 |
| `fix/*` | `develop` | `develop` | Bug 修复(非关键) |
| `release/*` | `develop` | `main` + `develop` | 发布准备和最终测试 |
| `hotfix/*` | `main` | `main` + `develop` | 关键生产 bug 修复 |

### 分支命名

使用描述性分支名称,前缀指示更改类型:

| 前缀 | 用途 | 示例 |
|--------|---------|---------|
| `feature/` | 新功能 | `feature/add-dark-mode` |
| `fix/` | Bug 修复 | `fix/memory-leak-in-worker` |
| `hotfix/` | 紧急生产修复 | `hotfix/critical-crash-fix` |
| `docs/` | 文档 | `docs/update-readme` |
| `refactor/` | 代码重构 | `refactor/simplify-auth-flow` |
| `test/` | 测试添加/修复 | `test/add-integration-tests` |
| `chore/` | 维护任务 | `chore/update-dependencies` |
| `release/` | 发布准备 | `release/v2.8.0` |
| `hotfix/` | 紧急修复 | `hotfix/critical-auth-bug` |

### 从哪里分支

```bash
# 对于功能和 bug 修复 - 始终从 develop 分支
=======
### Main Branches

| Branch | Purpose | Protected |
|--------|---------|-----------|
| `main` | Production-ready code. Only receives merges from `release/*` or `hotfix/*` branches. Every merge is tagged (v2.7.0, v2.8.0, etc.) | ✅ Yes |
| `develop` | Integration branch where all features and fixes are combined. This is the default target for all PRs. | ✅ Yes |

### Supporting Branches

| Branch Type | Branch From | Merge To | Purpose |
|-------------|-------------|----------|---------|
| `feature/*` | `develop` | `develop` | New features and enhancements |
| `fix/*` | `develop` | `develop` | Bug fixes (non-critical) |
| `release/*` | `develop` | `main` + `develop` | Release preparation and final testing |
| `hotfix/*` | `main` | `main` + `develop` | Critical production bug fixes |

### Branch Naming

Use descriptive branch names with a prefix indicating the type of change:

| Prefix | Purpose | Example |
|--------|---------|---------|
| `feature/` | New feature | `feature/add-dark-mode` |
| `fix/` | Bug fix | `fix/memory-leak-in-worker` |
| `hotfix/` | Urgent production fix | `hotfix/critical-crash-fix` |
| `docs/` | Documentation | `docs/update-readme` |
| `refactor/` | Code refactoring | `refactor/simplify-auth-flow` |
| `test/` | Test additions/fixes | `test/add-integration-tests` |
| `chore/` | Maintenance tasks | `chore/update-dependencies` |
| `release/` | Release preparation | `release/v2.8.0` |
| `hotfix/` | Emergency fixes | `hotfix/critical-auth-bug` |

### Where to Branch From

```bash
# For features and bug fixes - ALWAYS branch from develop
>>>>>>> upstream/develop
git checkout develop
git pull origin develop
git checkout -b feature/my-new-feature

<<<<<<< HEAD
# 仅对于 hotfix - 从 main 分支
=======
# For hotfixes only - branch from main
>>>>>>> upstream/develop
git checkout main
git pull origin main
git checkout -b hotfix/critical-fix
```

<<<<<<< HEAD
### Pull Request 目标

> ⚠️ **重要:** 所有 PR 应针对 `develop`,而非 `main`!

| 您的分支类型 | 目标分支 |
=======
### Pull Request Targets

> ⚠️ **Important:** All PRs should target `develop`, NOT `main`!

| Your Branch Type | Target Branch |
>>>>>>> upstream/develop
|------------------|---------------|
| `feature/*` | `develop` |
| `fix/*` | `develop` |
| `docs/*` | `develop` |
| `refactor/*` | `develop` |
| `test/*` | `develop` |
| `chore/*` | `develop` |
| `hotfix/*` | `main` (maintainers only) |
| `release/*` | `main` (maintainers only) |

<<<<<<< HEAD
### 发布流程(维护者)

准备发布新版本时:

```bash
# 1. 从 develop 创建发布分支
=======
### Release Process (Maintainers)

When ready to release a new version:

```bash
# 1. Create release branch from develop
>>>>>>> upstream/develop
git checkout develop
git pull origin develop
git checkout -b release/v2.8.0

<<<<<<< HEAD
# 2. 仅更新版本号、CHANGELOG、最终修复
# 发布分支中不允许新功能!

# 3. 合并到 main 并打标签
=======
# 2. Update version numbers, CHANGELOG, final fixes only
# No new features allowed in release branches!

# 3. Merge to main and tag
>>>>>>> upstream/develop
git checkout main
git merge release/v2.8.0
git tag v2.8.0
git push origin main --tags

<<<<<<< HEAD
# 4. 合并回 develop(重要!)
=======
# 4. Merge back to develop (important!)
>>>>>>> upstream/develop
git checkout develop
git merge release/v2.8.0
git push origin develop

<<<<<<< HEAD
# 5. 删除发布分支
=======
# 5. Delete release branch
>>>>>>> upstream/develop
git branch -d release/v2.8.0
git push origin --delete release/v2.8.0
```

<<<<<<< HEAD
### Beta 发布流程(维护者)

Beta 版本允许用户在稳定版发布前测试新功能。Beta 版本从 `develop` 分支发布。

**创建 Beta 版本:**

1. 在 GitHub 中进入 **Actions** → **Beta Release** 工作流
2. 点击 **Run workflow**
3. 输入 beta 版本(例如 `2.8.0-beta.1`)
4. 可选启用 dry run 在不发布的情况下测试
5. 点击 **Run workflow**

工作流将:
- 验证版本格式
- 更新 develop 上的 `package.json`
- 创建并推送标签(例如 `v2.8.0-beta.1`)
- 为所有平台构建安装程序
- 创建 GitHub 预发布

**版本格式:**
=======
### Beta Release Process (Maintainers)

Beta releases allow users to test new features before they're included in a stable release. Beta releases are published from the `develop` branch.

**Creating a Beta Release:**

1. Go to **Actions** → **Beta Release** workflow in GitHub
2. Click **Run workflow**
3. Enter the beta version (e.g., `2.8.0-beta.1`)
4. Optionally enable dry run to test without publishing
5. Click **Run workflow**

The workflow will:
- Validate the version format
- Update `package.json` on develop
- Create and push a tag (e.g., `v2.8.0-beta.1`)
- Build installers for all platforms
- Create a GitHub pre-release

**Version Format:**
>>>>>>> upstream/develop
```
X.Y.Z-beta.N   (e.g., 2.8.0-beta.1, 2.8.0-beta.2)
X.Y.Z-alpha.N  (e.g., 2.8.0-alpha.1)
X.Y.Z-rc.N     (e.g., 2.8.0-rc.1)
```

<<<<<<< HEAD
**对于用户:**
用户可以在 设置 → 更新 → "Beta 更新" 开关中选择接收 beta 更新。启用后,应用程序将检查并安装 beta 版本。用户可以随时切换回稳定版。

### Hotfix 工作流

对于无法等待正常发布周期的紧急生产修复:

**1. 从 main 创建 hotfix**
=======
**For Users:**
Users can opt into beta updates in Settings → Updates → "Beta Updates" toggle. When enabled, the app will check for and install beta versions. Users can switch back to stable at any time.

### Hotfix Workflow

For urgent production fixes that can't wait for the normal release cycle:

**1. Create hotfix from main**
>>>>>>> upstream/develop

```bash
git checkout main
git pull origin main
git checkout -b hotfix/150-critical-fix
```

<<<<<<< HEAD
**2. 修复问题**

```bash
# ... 进行更改 ...
git commit -m "hotfix: fix critical crash on startup"
```

**3. 打开 PR 到 main(快速审核)**
=======
**2. Fix the issue**

```bash
# ... make changes ...
git commit -m "hotfix: fix critical crash on startup"
```

**3. Open PR to main (fast-track review)**
>>>>>>> upstream/develop

```bash
gh pr create --base main --title "hotfix: fix critical crash on startup"
```

<<<<<<< HEAD
**4. 合并到 main 后,同步到 develop**
=======
**4. After merge to main, sync to develop**
>>>>>>> upstream/develop

```bash
git checkout develop
git pull origin develop
git merge main
git push origin develop
```

```
<<<<<<< HEAD
main ─────●─────●─────●─────●───── (生产)
          ↑     ↑     ↑     ↑
develop ──●─────●─────●─────●───── (集成)
          ↑     ↑     ↑
feature/123 ────●
feature/124 ──────────●
hotfix/125 ─────────────────●───── (从 main, 合并到两者)
```

> **注意:** Hotfix 从 `main` 分支并先合并到 `main`,然后同步回 `develop` 以保持分支对齐。

### 提交消息

编写清晰、简洁的提交消息,解释更改背后的"原因":

```bash
# 好的
git commit -m "Add retry logic for failed API calls

为瞬态故障实现指数退避。
修复 #123"

# 避免
git commit -m "修复东西"
git commit -m "WIP"
```

**格式:**
=======
main ─────●─────●─────●─────●───── (production)
          ↑     ↑     ↑     ↑
develop ──●─────●─────●─────●───── (integration)
          ↑     ↑     ↑
feature/123 ────●
feature/124 ──────────●
hotfix/125 ─────────────────●───── (from main, merge to both)
```

> **Note:** Hotfixes branch FROM `main` and merge TO `main` first, then sync back to `develop` to keep branches aligned.

### Commit Messages

Write clear, concise commit messages that explain the "why" behind changes:

```bash
# Good
git commit -m "Add retry logic for failed API calls

Implements exponential backoff for transient failures.
Fixes #123"

# Avoid
git commit -m "fix stuff"
git commit -m "WIP"
```

**Format:**
>>>>>>> upstream/develop
```
<type>: <subject>

<body>

<footer>
```

- **type**: feat, fix, docs, style, refactor, test, chore
<<<<<<< HEAD
- **subject**: 简短描述(最多 50 字符,祈使语气)
- **body**: 如需要,详细说明(在 72 字符处换行)
- **footer**: 引用问题,破坏性更改

### PR 规范

**变基:**
- 在打开 PR 和合并前 **变基到 develop** 以保持线性历史
- 使用 `git fetch origin && git rebase origin/develop` 同步您的分支
- 强制推送变基分支时使用 `--force-with-lease`(比 `--force` 更安全)
- 在主动审核期间强制推送后通知审阅者
- **例外:** PR 获批且其他人已审核特定提交后,绝不要变基

**提交组织:**
- **将修复提交**(拼写错误、"oops"、审核反馈)压缩到其父提交中
- **保持逻辑上不同的更改** 作为可独立还原的单独提交
- 每个提交应能独立编译并通过测试
- 最终 PR 中不要有 "WIP"、"fix tests" 或 "lint" 提交 - 压缩这些

**请求审核之前:**
```bash
# 确保与 develop 同步
git fetch origin && git rebase origin/develop

# 清理提交历史(压缩修复,重写消息)
git rebase -i origin/develop

# 安全地强制推送
git push --force-with-lease

# 验证一切正常
=======
- **subject**: Short description (50 chars max, imperative mood)
- **body**: Detailed explanation if needed (wrap at 72 chars)
- **footer**: Reference issues, breaking changes

### PR Hygiene

**Rebasing:**
- **Rebase onto develop** before opening a PR and before merge to maintain linear history
- Use `git fetch origin && git rebase origin/develop` to sync your branch
- Use `--force-with-lease` when force-pushing rebased branches (safer than `--force`)
- Notify reviewers after force-pushing during active review
- **Exception:** Never rebase after PR is approved and others have reviewed specific commits

**Commit organization:**
- **Squash fixup commits** (typos, "oops", review feedback) into their parent commits
- **Keep logically distinct changes** as separate commits that could be reverted independently
- Each commit should compile and pass tests independently
- No "WIP", "fix tests", or "lint" commits in final PR - squash these

**Before requesting review:**
```bash
# Ensure up-to-date with develop
git fetch origin && git rebase origin/develop

# Clean up commit history (squash fixups, reword messages)
git rebase -i origin/develop

# Force push with safety check
git push --force-with-lease

# Verify everything works
>>>>>>> upstream/develop
npm run test:backend
cd apps/frontend && npm test && npm run lint && npm run typecheck
```

<<<<<<< HEAD
**PR 大小:**
- 保持 PR 较小(理想情况下 <400 行更改)
- 如可能,将大功能拆分为堆叠 PR

## Pull Request 流程

1. **Fork 仓库** 并从 `develop`(而非 main!)创建您的分支
=======
**PR size:**
- Keep PRs small (<400 lines changed ideally)
- Split large features into stacked PRs if possible

## Pull Request Process

1. **Fork the repository** and create your branch from `develop` (not main!)
>>>>>>> upstream/develop

   ```bash
   git checkout develop
   git pull origin develop
   git checkout -b feature/your-feature-name
   ```

<<<<<<< HEAD
2. **进行更改**,遵循代码风格指南

3. **彻底测试:**
   ```bash
   # Python(从仓库根目录)
   npm run test:backend

   # 前端
   cd apps/frontend && npm test && npm run lint && npm run typecheck
   ```

4. **更新文档**,如果您的更改影响:
   - 公共 API
   - 配置选项
   - 面向用户的行为

5. **创建 Pull Request:**
   - 使用清晰、描述性的标题
   - 引用任何相关问题
   - 描述您做了什么更改以及为什么
   - 对于 UI 更改包含截图
   - 列出任何破坏性更改

6. **PR 标题格式:**
   ```
   <type>: <description>
   ```
   示例:
   - `feat: 添加自定义提示词支持`
   - `fix: 解决工作进程中的内存泄漏`
   - `docs: 更新安装说明`

7. **审核流程:**
   - 及时处理审阅者反馈
   - 保持 PR 专注于单一问题
   - 如要求,压缩提交

## 问题报告

### Bug 报告

报告 bug 时,请包含:

1. 描述问题的**清晰标题**
2. **环境详情:**
   - 操作系统和版本
   - Python 版本
   - Node.js 版本(对于 UI 问题)
   - Auto Claude 版本
3. **复现问题的步骤**
4. **预期行为** vs **实际行为**
5. **错误消息**或日志(如适用)
6. **截图**(对于 UI 问题)

### 功能请求

请求功能时:

1. **描述**您要解决的问题
2. **解释您提出的解决方案**
3. **考虑**您想到的替代方案
4. **提供**您的用例上下文

## 架构概览

Auto Claude 由两个主要部分组成:

### Python 后端 (`apps/backend/`)

核心自主编码框架:

- **入口点**: `run.py`(构建运行器), `spec_runner.py`(规范创建器)
- **智能体系统**: `agent.py`, `client.py`, `prompts/`
- **执行**: `coordinator.py`(并行), `worktree.py`(隔离)
- **记忆**: `memory.py`(基于文件), `graphiti_memory.py`(基于图)
- **QA**: `qa_loop.py`, `prompts/qa_*.md`

### Electron 前端 (`apps/frontend/`)

桌面界面:

- **主进程**: `src/main/` - Electron 主进程, IPC 处理程序
- **渲染器**: `src/renderer/` - React UI 组件
- **共享**: `src/shared/` - 类型和工具

详细架构信息请参阅 [CLAUDE.md](CLAUDE.md)。

---

## 有问题?

如果您有关于贡献的问题,请随时:

1. 打开带有 `question` 标签的 GitHub issue
2. 查看现有问题和讨论

感谢您为 Auto Claude 做贡献!
=======
2. **Make your changes** following the code style guidelines

3. **Test thoroughly**:
   ```bash
   # Python (from repository root)
   npm run test:backend

   # Frontend
   cd apps/frontend && npm test && npm run lint && npm run typecheck
   ```

4. **Update documentation** if your changes affect:
   - Public APIs
   - Configuration options
   - User-facing behavior

5. **Create the Pull Request**:
   - Use a clear, descriptive title
   - Reference any related issues
   - Describe what changes you made and why
   - Include screenshots for UI changes
   - List any breaking changes

6. **PR Title Format**:
   ```
   <type>: <description>
   ```
   Examples:
   - `feat: Add support for custom prompts`
   - `fix: Resolve memory leak in worker process`
   - `docs: Update installation instructions`

7. **Review Process**:
   - Address reviewer feedback promptly
   - Keep the PR focused on a single concern
   - Squash commits if requested

## Issue Reporting

### Bug Reports

When reporting a bug, include:

1. **Clear title** describing the issue
2. **Environment details**:
   - OS and version
   - Python version
   - Node.js version (for UI issues)
   - Auto Claude version
3. **Steps to reproduce** the issue
4. **Expected behavior** vs **actual behavior**
5. **Error messages** or logs (if applicable)
6. **Screenshots** (for UI issues)

### Feature Requests

When requesting a feature:

1. **Describe the problem** you're trying to solve
2. **Explain your proposed solution**
3. **Consider alternatives** you've thought about
4. **Provide context** on your use case

## Architecture Overview

Auto Claude consists of two main parts:

### Python Backend (`apps/backend/`)

The core autonomous coding framework:

- **Entry Points**: `run.py` (build runner), `spec_runner.py` (spec creator)
- **Agent System**: `agent.py`, `client.py`, `prompts/`
- **Execution**: `coordinator.py` (parallel), `worktree.py` (isolation)
- **Memory**: `memory.py` (file-based), `graphiti_memory.py` (graph-based)
- **QA**: `qa_loop.py`, `prompts/qa_*.md`

### Electron Frontend (`apps/frontend/`)

Desktop interface:

- **Main Process**: `src/main/` - Electron main process, IPC handlers
- **Renderer**: `src/renderer/` - React UI components
- **Shared**: `src/shared/` - Types and utilities

For detailed architecture information, see [CLAUDE.md](CLAUDE.md).

---

## Questions?

If you have questions about contributing, feel free to:

1. Open a GitHub issue with the `question` label
2. Review existing issues and discussions

Thank you for contributing to Auto Claude!
>>>>>>> upstream/develop
