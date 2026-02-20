<<<<<<< HEAD
# 发布流程

本文档描述如何为 Auto Claude 创建发布。

## 概述

Auto Claude 使用自动化发布流水线,确保仅在所有构建成功后才发布发布。这可以防止文档和实际发布之间的版本不匹配。
=======
# Release Process

This document describes how releases are created for Auto Claude.

## Overview

Auto Claude uses an automated release pipeline that ensures releases are only published after all builds succeed. This prevents version mismatches between documentation and actual releases.
>>>>>>> upstream/develop

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           RELEASE FLOW                                       │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   develop branch                    main branch                              │
│   ──────────────                    ───────────                              │
│        │                                 │                                   │
│        │  1. bump-version.js             │                                   │
│        │     (creates commit)            │                                   │
│        │                                 │                                   │
│        ▼                                 │                                   │
│   ┌─────────┐                           │                                   │
│   │ v2.8.0  │  2. Create PR             │                                   │
│   │ commit  │ ────────────────────►     │                                   │
│   └─────────┘                           │                                   │
│                                          │                                   │
│                           3. Merge PR    ▼                                   │
│                                    ┌──────────┐                              │
│                                    │ v2.8.0   │                              │
│                                    │ on main  │                              │
│                                    └────┬─────┘                              │
│                                         │                                    │
│                     ┌───────────────────┴───────────────────┐               │
│                     │     GitHub Actions (automatic)         │               │
│                     ├───────────────────────────────────────┤               │
│                     │ 4. prepare-release.yml                 │               │
│                     │    - Detects version > latest tag      │               │
│                     │    - Creates tag v2.8.0                │               │
│                     │                                        │               │
│                     │ 5. release.yml (triggered by tag)      │               │
│                     │    - Builds macOS (Intel + ARM)        │               │
│                     │    - Builds Windows                    │               │
│                     │    - Builds Linux                      │               │
│                     │    - Generates changelog               │               │
│                     │    - Creates GitHub release            │               │
│                     │    - Updates README                    │               │
│                     └───────────────────────────────────────┘               │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

<<<<<<< HEAD
## 对于维护者: 创建发布

### 步骤 1: 升级版本

在您的开发分支上(通常是 `develop` 或功能分支):

```bash
# 导航到项目根目录
cd /path/to/auto-claude

# 升级版本(选择一个)
node scripts/bump-version.js patch   # 2.7.1 -> 2.7.2 (bug 修复)
node scripts/bump-version.js minor   # 2.7.1 -> 2.8.0 (新功能)
node scripts/bump-version.js major   # 2.7.1 -> 3.0.0 (破坏性更改)
node scripts/bump-version.js 2.8.0   # 设置特定版本
```

这将:
- 更新 `apps/frontend/package.json`
- 更新 `package.json`(根目录)
- 更新 `apps/backend/__init__.py`
- 检查 `CHANGELOG.md` 是否有新版本的条目(如果缺失则警告)
- 创建消息为 `chore: bump version to X.Y.Z` 的提交

### 步骤 2: 更新 CHANGELOG.md(必需)

**重要: 如果 CHANGELOG.md 没有新版本的条目,发布将失败。**

在文件顶部向 `CHANGELOG.md` 添加发布说明:
=======
## For Maintainers: Creating a Release

### Step 1: Bump the Version

On your development branch (typically `develop` or a feature branch):

```bash
# Navigate to project root
cd /path/to/auto-claude

# Bump version (choose one)
node scripts/bump-version.js patch   # 2.7.1 -> 2.7.2 (bug fixes)
node scripts/bump-version.js minor   # 2.7.1 -> 2.8.0 (new features)
node scripts/bump-version.js major   # 2.7.1 -> 3.0.0 (breaking changes)
node scripts/bump-version.js 2.8.0   # Set specific version
```

This will:
- Update `apps/frontend/package.json`
- Update `package.json` (root)
- Update `apps/backend/__init__.py`
- Check if `CHANGELOG.md` has an entry for the new version (warns if missing)
- Create a commit with message `chore: bump version to X.Y.Z`

### Step 2: Update CHANGELOG.md (REQUIRED)

**IMPORTANT: The release will fail if CHANGELOG.md doesn't have an entry for the new version.**

Add release notes to `CHANGELOG.md` at the top of the file:
>>>>>>> upstream/develop

```markdown
## 2.8.0 - Your Release Title

### ✨ New Features
- Feature description

### 🛠️ Improvements
- Improvement description

### 🐛 Bug Fixes
- Fix description

---
```

Then amend the version bump commit:

```bash
git add CHANGELOG.md
git commit --amend --no-edit
```

<<<<<<< HEAD
### 步骤 3: 推送并创建 PR

```bash
# 推送您的分支
git push origin your-branch

# 创建 PR 到 main(通过 GitHub UI 或 gh CLI)
gh pr create --base main --title "Release v2.8.0"
```

### 步骤 4: 合并到 Main

PR 获批并合并到 `main` 后,GitHub Actions 将自动:

1. **检测版本升级** (`prepare-release.yml`)
2. **验证 CHANGELOG.md** 是否有新版本的条目(如果缺失则失败)
3. **从 CHANGELOG.md 提取发布说明**
4. **创建 git 标签**(例如 `v2.8.0`)
5. **触发发布工作流** (`release.yml`)
6. **为所有平台构建二进制文件:**
   - macOS Intel (x64) - 代码签名和公证
   - macOS Apple Silicon (arm64) - 代码签名和公证
   - Windows (NSIS 安装程序) - 代码签名
   - Linux (AppImage + .deb)
7. **使用 VirusTotal 扫描二进制文件**
8. **使用 CHANGELOG.md 中的发布说明创建 GitHub 发布**
9. **使用新版本徽章和下载链接更新 README**

### 步骤 5: 验证

合并后,检查:
=======
### Step 3: Push and Create PR

```bash
# Push your branch
git push origin your-branch

# Create PR to main (via GitHub UI or gh CLI)
gh pr create --base main --title "Release v2.8.0"
```

### Step 4: Merge to Main

Once the PR is approved and merged to `main`, GitHub Actions will automatically:

1. **Detect the version bump** (`prepare-release.yml`)
2. **Validate CHANGELOG.md** has an entry for the new version (FAILS if missing)
3. **Extract release notes** from CHANGELOG.md
4. **Create a git tag** (e.g., `v2.8.0`)
5. **Trigger the release workflow** (`release.yml`)
6. **Build binaries** for all platforms:
   - macOS Intel (x64) - code signed & notarized
   - macOS Apple Silicon (arm64) - code signed & notarized
   - Windows (NSIS installer) - code signed
   - Linux (AppImage + .deb)
7. **Scan binaries** with VirusTotal
8. **Create GitHub release** with release notes from CHANGELOG.md
9. **Update README** with new version badge and download links

### Step 5: Verify

After merging, check:
>>>>>>> upstream/develop
- [GitHub Actions](https://github.com/AndyMik90/Auto-Claude/actions) - ensure all workflows pass
- [Releases](https://github.com/AndyMik90/Auto-Claude/releases) - verify release was created
- [README](https://github.com/AndyMik90/Auto-Claude#download) - confirm version updated

<<<<<<< HEAD
## 版本编号

We follow [Semantic Versioning](https://semver.org/):

- **MAJOR** (X.0.0): 破坏性更改,不兼容的 API 更改
- **MINOR** (0.X.0): 新功能,向后兼容
- **PATCH** (0.0.X): Bug 修复,向后兼容

## 更新日志管理

发布说明在 `CHANGELOG.md` 中管理并用于 GitHub 发布。

### 更新日志格式

`CHANGELOG.md` 中的每个版本条目应遵循此格式:
=======
## Version Numbering

We follow [Semantic Versioning](https://semver.org/):

- **MAJOR** (X.0.0): Breaking changes, incompatible API changes
- **MINOR** (0.X.0): New features, backwards compatible
- **PATCH** (0.0.X): Bug fixes, backwards compatible

## Changelog Management

Release notes are managed in `CHANGELOG.md` and used for GitHub releases.

### Changelog Format

Each version entry in `CHANGELOG.md` should follow this format:
>>>>>>> upstream/develop

```markdown
## X.Y.Z - Release Title

### ✨ New Features
- Feature description with context

### 🛠️ Improvements
- Improvement description

### 🐛 Bug Fixes
- Fix description

---
```

<<<<<<< HEAD
### 更新日志验证

发布工作流**验证** `CHANGELOG.md` 是否有正在发布的版本的条目:

- 如果条目**缺失**,发布将被**阻止**并显示清晰的错误消息
- 如果条目**存在**,其内容将用于 GitHub 发布说明

### 编写好的发布说明

- **具体**: 不要写"修复 bug",而写"修复打开大文件时的崩溃"
- **按影响分组**: 功能优先,然后是改进,最后是修复
- **致谢贡献者**: 提及重大变更的贡献者
- **链接问题**: 在适当时引用 GitHub 问题(例如"修复 #123")

## 工作流

| 工作流 | 触发条件 | 用途 |
|----------|---------|---------|
| `prepare-release.yml` | 推送到 `main` | 检测版本升级,**验证 CHANGELOG.md**,创建标签 |
| `release.yml` | 推送标签 `v*` | 构建二进制文件,提取更新日志,创建发布 |
| `update-readme`(在 release.yml 中) | 发布后 | 使用新版本更新 README |

## 故障排除

### 合并后发布未触发

1. 检查 `package.json` 中的版本是否大于最新标签:
=======
### Changelog Validation

The release workflow **validates** that `CHANGELOG.md` has an entry for the version being released:

- If the entry is **missing**, the release is **blocked** with a clear error message
- If the entry **exists**, its content is used for the GitHub release notes

### Writing Good Release Notes

- **Be specific**: Instead of "Fixed bug", write "Fixed crash when opening large files"
- **Group by impact**: Features first, then improvements, then fixes
- **Credit contributors**: Mention contributors for significant changes
- **Link issues**: Reference GitHub issues where relevant (e.g., "Fixes #123")

## Workflows

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `prepare-release.yml` | Push to `main` | Detects version bump, **validates CHANGELOG.md**, creates tag |
| `release.yml` | Tag `v*` pushed | Builds binaries, extracts changelog, creates release |
| `update-readme` (in release.yml) | After release | Updates README with new version |

## Troubleshooting

### Release didn't trigger after merge

1. Check if version in `package.json` is greater than latest tag:
>>>>>>> upstream/develop
   ```bash
   git tag -l 'v*' --sort=-version:refname | head -1
   cat apps/frontend/package.json | grep version
   ```

<<<<<<< HEAD
2. 确保合并提交触及了 `package.json`:
=======
2. Ensure the merge commit touched `package.json`:
>>>>>>> upstream/develop
   ```bash
   git diff HEAD~1 --name-only | grep package.json
   ```

<<<<<<< HEAD
### 发布被阻止: 缺少更新日志条目

如果您在工作流中看到"CHANGELOG VALIDATION FAILED":

1. `prepare-release.yml` 工作流验证了 `CHANGELOG.md` 没有新版本的条目
2. **修复**: 向 `CHANGELOG.md` 添加格式为 `## X.Y.Z - 标题` 的条目
3. 提交并推送更新日志更新
4. 当更改推送到 `main` 时,工作流将自动重试

```bash
# 添加更新日志条目,然后:
=======
### Release blocked: Missing changelog entry

If you see "CHANGELOG VALIDATION FAILED" in the workflow:

1. The `prepare-release.yml` workflow validated that `CHANGELOG.md` doesn't have an entry for the new version
2. **Fix**: Add an entry to `CHANGELOG.md` with the format `## X.Y.Z - Title`
3. Commit and push the changelog update
4. The workflow will automatically retry when the changes are pushed to `main`

```bash
# Add changelog entry, then:
>>>>>>> upstream/develop
git add CHANGELOG.md
git commit -m "docs: add changelog for vX.Y.Z"
git push origin main
```

<<<<<<< HEAD
### 创建标签后构建失败

- 如果构建失败,发布将不会发布
- 修复问题并创建新的补丁版本
- 不要重用失败版本号

### README 显示错误版本

- README 仅在成功发布后更新
- 如果发布失败,README 保留先前版本(这是故意的)
- 成功发布后,README 将自动更新

## 手动发布(仅紧急情况)

在需要绕过自动化流程的罕见情况下:

```bash
# 手动创建标签(不推荐)
git tag -a v2.8.0 -m "Release v2.8.0"
git push origin v2.8.0

# 这将直接触发 release.yml
```

**警告:** 仅在确定 package.json 中的版本与标签匹配时才这样做。

## 安全性

- 所有 macOS 二进制文件均使用 Apple 开发者证书进行代码签名
- 所有 macOS 二进制文件均由 Apple 公证
- Windows 二进制文件已进行代码签名
- 所有二进制文件均使用 VirusTotal 扫描
- 为所有工件生成 SHA256 校验和
=======
### Build failed after tag was created

- The release won't be published if builds fail
- Fix the issue and create a new patch version
- Don't reuse failed version numbers

### README shows wrong version

- README is only updated after successful release
- If release failed, README keeps the previous version (this is intentional)
- Once you successfully release, README will update automatically

## Manual Release (Emergency Only)

In rare cases where you need to bypass the automated flow:

```bash
# Create tag manually (NOT RECOMMENDED)
git tag -a v2.8.0 -m "Release v2.8.0"
git push origin v2.8.0

# This will trigger release.yml directly
```

**Warning:** Only do this if you're certain the version in package.json matches the tag.

## Security

- All macOS binaries are code signed with Apple Developer certificate
- All macOS binaries are notarized by Apple
- Windows binaries are code signed
- All binaries are scanned with VirusTotal
- SHA256 checksums are generated for all artifacts
>>>>>>> upstream/develop
