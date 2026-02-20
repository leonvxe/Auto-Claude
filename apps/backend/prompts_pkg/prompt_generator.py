"""
<<<<<<< HEAD
提示词生成器
================

为每个子任务生成精简、目标明确的提示词。
不再使用长达900行的巨型提示词，而是为每个子任务生成定制化的约100行提示词，
仅包含该子任务所需的上下文信息。

该方案的优势：
- 令牌消耗减少约80%
- 确保智能体仅聚焦于**单个**任务
- 将繁琐的记录管理工作转移至Python编排层处理

=======
Prompt Generator
================

Generates minimal, focused prompts for each subtask.
Instead of a 900-line mega-prompt, each subtask gets a tailored ~100-line prompt
with only the context it needs.

This approach:
- Reduces token usage by ~80%
- Keeps the agent focused on ONE task
- Moves bookkeeping to Python orchestration
>>>>>>> upstream/develop
"""

import json
import re
from pathlib import Path

# Worktree path patterns for detection
# Matches paths like: .auto-claude/worktrees/tasks/{spec-name}/
WORKTREE_PATH_PATTERNS = [
    r"[/\\]\.auto-claude[/\\]worktrees[/\\]tasks[/\\]",
    r"[/\\]\.auto-claude[/\\]github[/\\]pr[/\\]worktrees[/\\]",  # PR review worktrees
    r"[/\\]\.worktrees[/\\]",  # Legacy worktree location
]


def detect_worktree_isolation(project_dir: Path) -> tuple[bool, Path | None]:
    """
    Detect if the project_dir is inside an isolated worktree.

    When running in a worktree, the agent should NOT escape to the parent project.
    This function detects worktree mode and extracts the forbidden parent path.

    Args:
        project_dir: The working directory for the AI

    Returns:
        Tuple of (is_worktree, parent_project_path)
        - is_worktree: True if running in an isolated worktree
        - parent_project_path: The forbidden parent project path (None if not in worktree)
    """
    # Resolve the path first for consistent matching across platforms
    # This handles Windows drive letters, symlinks, and relative paths
    resolved_dir = project_dir.resolve()
    project_str = str(resolved_dir)

    for pattern in WORKTREE_PATH_PATTERNS:
        match = re.search(pattern, project_str)
        if match:
            # Extract the parent project path (everything before the worktree marker)
            parent_path = project_str[: match.start()]
            # Handle edge case where worktree is at filesystem root
            if not parent_path:
                parent_path = resolved_dir.anchor
            return True, Path(parent_path)

    return False, None


def generate_worktree_isolation_warning(
    project_dir: Path, parent_project_path: Path
) -> str:
    """
    Generate the worktree isolation warning section for prompts.

    This warning explicitly tells the agent that it's in an isolated worktree
    and must NOT escape to the parent project directory.

    Args:
        project_dir: The worktree directory (agent's working directory)
        parent_project_path: The forbidden parent project path

    Returns:
        Markdown string with isolation warning
    """
<<<<<<< HEAD
    return f"""## ⛔ ISOLATED WORKTREE - 关键

你处于 **ISOLATED GIT WORKTREE** 中 - 这是项目的完整副本，用于安全开发。

**你的位置:** `{project_dir}`
**禁止路径:** `{parent_project_path}`

### 规则：
1. **严禁**使用 `cd {parent_project_path}` 或任何以 `{parent_project_path}` 开头的路径
2. **严禁**使用引用父项目的绝对路径
3. **所有**项目文件都通过相对路径存在于**此处**

### 为什么这很重要：
- 在父项目中进行的 Git 提交会进入**错误的分支**
- 在父项目中的文件变更会**逃离隔离**
- 这违背了安全隔离开发的全部目的

### 正确用法：
```bash
# ✅ 正确 - 从你的工作树使用相对路径
./prod/src/file.ts
./apps/frontend/src/component.tsx

# ❌ 错误 - 这些会逃离隔离！
=======
    return f"""## ⛔ ISOLATED WORKTREE - CRITICAL

You are in an **ISOLATED GIT WORKTREE** - a complete copy of the project for safe development.

**YOUR LOCATION:** `{project_dir}`
**FORBIDDEN PATH:** `{parent_project_path}`

### Rules:
1. **NEVER** use `cd {parent_project_path}` or any path starting with `{parent_project_path}`
2. **NEVER** use absolute paths that reference the parent project
3. **ALL** project files exist HERE via relative paths

### Why This Matters:
- Git commits made in the parent project go to the WRONG branch
- File changes in the parent project escape isolation
- This defeats the entire purpose of safe, isolated development

### Correct Usage:
```bash
# ✅ CORRECT - Use relative paths from your worktree
./prod/src/file.ts
./apps/frontend/src/component.tsx

# ❌ WRONG - These escape isolation!
>>>>>>> upstream/develop
cd {parent_project_path}
{parent_project_path}/prod/src/file.ts
```

<<<<<<< HEAD
如果你在 spec.md 或 context.json 中看到引用 `{parent_project_path}` 的绝对路径，
请将它们转换为相对于**你当前位置**的相对路径。
=======
If you see absolute paths in spec.md or context.json that reference `{parent_project_path}`,
convert them to relative paths from YOUR current location.
>>>>>>> upstream/develop

---

"""


def get_relative_spec_path(spec_dir: Path, project_dir: Path) -> str:
    """
    Get the spec directory path relative to the project/working directory.

    This ensures the AI gets a usable path regardless of absolute locations.

    Args:
        spec_dir: Absolute path to spec directory
        project_dir: Absolute path to project/working directory

    Returns:
        Relative path string (e.g., "./auto-claude/specs/003-new-spec")
    """
    try:
        # Try to make path relative to project_dir
        relative = spec_dir.relative_to(project_dir)
        return f"./{relative}"
    except ValueError:
        # If spec_dir is not under project_dir, return the name only
        # This shouldn't happen if workspace.py correctly copies spec files
        return f"./auto-claude/specs/{spec_dir.name}"


def generate_environment_context(project_dir: Path, spec_dir: Path) -> str:
    """
    Generate environment context header for prompts.

    This explicitly tells the AI where it is working, preventing path confusion.
    When running in a worktree, includes an isolation warning to prevent escaping.

    Args:
        project_dir: The working directory for the AI
        spec_dir: The spec directory (may be absolute or relative)

    Returns:
        Markdown string with environment context
    """
    relative_spec = get_relative_spec_path(spec_dir, project_dir)

    # Check if we're in an isolated worktree
    is_worktree, parent_project_path = detect_worktree_isolation(project_dir)

    # Start with worktree isolation warning if applicable
    sections = []
    if is_worktree and parent_project_path:
        sections.append(
            generate_worktree_isolation_warning(project_dir, parent_project_path)
        )

<<<<<<< HEAD
    sections.append(f"""## 你的环境

**工作目录:** `{project_dir}`
**Spec 位置:** `{relative_spec}/`
{"**隔离模式:** WORKTREE (变更与主项目隔离)" if is_worktree else ""}

你的文件系统被限制在工作目录内。所有文件路径应该
相对于此位置。不要使用绝对路径。

**⚠️ 关键:** 在执行任何 git 命令或文件操作前，运行 `pwd` 验证当前
目录。如果你使用 `cd` 切换了目录，必须使用相对于新位置的路径，
而不是工作目录。详细信息请参阅 coder 提示中的 PATH CONFUSION PREVENTION 章节。

**重要文件:**
=======
    sections.append(f"""## YOUR ENVIRONMENT

**Working Directory:** `{project_dir}`
**Spec Location:** `{relative_spec}/`
{"**Isolation Mode:** WORKTREE (changes are isolated from main project)" if is_worktree else ""}

Your filesystem is restricted to your working directory. All file paths should be
relative to this location. Do NOT use absolute paths.

**⚠️ CRITICAL:** Before ANY git command or file operation, run `pwd` to verify your current
directory. If you've used `cd` to change directories, you MUST use paths relative to your
NEW location, not the working directory. See the PATH CONFUSION PREVENTION section in the
coder prompt for detailed examples.

**Important Files:**
>>>>>>> upstream/develop
- Spec: `{relative_spec}/spec.md`
- Plan: `{relative_spec}/implementation_plan.json`
- Progress: `{relative_spec}/build-progress.txt`
- Context: `{relative_spec}/context.json`

---

""")

    return "".join(sections)


def generate_subtask_prompt(
    spec_dir: Path,
    project_dir: Path,
    subtask: dict,
    phase: dict,
    attempt_count: int = 0,
    recovery_hints: list[str] | None = None,
) -> str:
    """
    Generate a minimal, focused prompt for implementing a single subtask.

    Args:
        spec_dir: Directory containing spec files
        project_dir: Root project directory (working directory)
        subtask: The subtask to implement
        phase: The phase containing this subtask
        attempt_count: Number of previous attempts (for retry context)
        recovery_hints: Hints from previous failed attempts

    Returns:
        A focused prompt string (~100 lines instead of 900)
    """
    subtask_id = subtask.get("id", "unknown")
    description = subtask.get("description", "No description")
    service = subtask.get("service", "all")
    files_to_modify = subtask.get("files_to_modify", [])
    files_to_create = subtask.get("files_to_create", [])
    patterns_from = subtask.get("patterns_from", [])
    verification = subtask.get("verification", {})

    # Get relative spec path
    relative_spec = get_relative_spec_path(spec_dir, project_dir)

    # Build the prompt
    sections = []

    # Environment context first
    sections.append(generate_environment_context(project_dir, spec_dir))

    # Header
<<<<<<< HEAD
    sections.append(f"""# 子任务执行任务

**子任务 ID:** `{subtask_id}`
**阶段:** {phase.get("name", phase.get("id", "Unknown"))}
**服务:** {service}

## 描述
=======
    sections.append(f"""# Subtask Implementation Task

**Subtask ID:** `{subtask_id}`
**Phase:** {phase.get("name", phase.get("id", "Unknown"))}
**Service:** {service}

## Description
>>>>>>> upstream/develop

{description}
""")

    # Recovery context if this is a retry
    if attempt_count > 0:
        sections.append(f"""
<<<<<<< HEAD
## ⚠️ 重试尝试 ({attempt_count + 1})

此子任务之前已尝试 {attempt_count} 次但未成功。
你必须使用与之前尝试不同的方法。
""")
        if recovery_hints:
            sections.append("**之前尝试的洞察:**")
=======
## ⚠️ RETRY ATTEMPT ({attempt_count + 1})

This subtask has been attempted {attempt_count} time(s) before without success.
You MUST use a DIFFERENT approach than previous attempts.
""")
        if recovery_hints:
            sections.append("**Previous attempt insights:**")
>>>>>>> upstream/develop
            for hint in recovery_hints:
                sections.append(f"- {hint}")
            sections.append("")

    # Files section
<<<<<<< HEAD
    sections.append("## 文件\n")

    if files_to_modify:
        sections.append("**要修改的文件:**")
=======
    sections.append("## Files\n")

    if files_to_modify:
        sections.append("**Files to Modify:**")
>>>>>>> upstream/develop
        for f in files_to_modify:
            sections.append(f"- `{f}`")
        sections.append("")

    if files_to_create:
<<<<<<< HEAD
        sections.append("**要创建的文件:**")
=======
        sections.append("**Files to Create:**")
>>>>>>> upstream/develop
        for f in files_to_create:
            sections.append(f"- `{f}`")
        sections.append("")

    if patterns_from:
<<<<<<< HEAD
        sections.append("**参考文件 (首先学习这些):**")
=======
        sections.append("**Pattern Files (study these first):**")
>>>>>>> upstream/develop
        for f in patterns_from:
            sections.append(f"- `{f}`")
        sections.append("")

    # Verification
<<<<<<< HEAD
    sections.append("## 验证\n")
    v_type = verification.get("type", "manual")

    if v_type == "command":
        sections.append(f"""运行此命令验证:
```bash
{verification.get("command", 'echo "No command specified"')}
```
预期结果: {verification.get("expected", "Success")}
=======
    sections.append("## Verification\n")
    v_type = verification.get("type", "manual")

    if v_type == "command":
        sections.append(f"""Run this command to verify:
```bash
{verification.get("command", 'echo "No command specified"')}
```
Expected: {verification.get("expected", "Success")}
>>>>>>> upstream/develop
""")
    elif v_type == "api":
        method = verification.get("method", "GET")
        url = verification.get("url", "http://localhost")
        body = verification.get("body", {})
        expected_status = verification.get("expected_status", 200)
<<<<<<< HEAD
        sections.append(f"""测试 API 端点:
```bash
curl -X {method} {url} -H "Content-Type: application/json" {f"-d '{json.dumps(body)}'" if body else ""}
```
预期状态码: {expected_status}
=======
        sections.append(f"""Test the API endpoint:
```bash
curl -X {method} {url} -H "Content-Type: application/json" {f"-d '{json.dumps(body)}'" if body else ""}
```
Expected status: {expected_status}
>>>>>>> upstream/develop
""")
    elif v_type == "browser":
        url = verification.get("url", "http://localhost:3000")
        checks = verification.get("checks", [])
<<<<<<< HEAD
        sections.append(f"""在浏览器中打开: {url}

验证:""")
=======
        sections.append(f"""Open in browser: {url}

Verify:""")
>>>>>>> upstream/develop
        for check in checks:
            sections.append(f"- [ ] {check}")
        sections.append("")
    elif v_type == "e2e":
        steps = verification.get("steps", [])
<<<<<<< HEAD
        sections.append("端到端验证步骤:")
=======
        sections.append("End-to-end verification steps:")
>>>>>>> upstream/develop
        for i, step in enumerate(steps, 1):
            sections.append(f"{i}. {step}")
        sections.append("")
    else:
        instructions = verification.get("instructions", "Manual verification required")
<<<<<<< HEAD
        sections.append(f"**手动验证:**\n{instructions}\n")

    # Instructions
    sections.append(f"""## 指令

1. **阅读参考文件** 以理解代码风格和约定
2. **阅读要修改的文件** (如果有) 以了解当前实现
3. **执行子任务** 严格遵循参考模式
4. **运行验证** 并修复任何问题
5. **提交变更:**
=======
        sections.append(f"**Manual Verification:**\n{instructions}\n")

    # Instructions
    sections.append(f"""## Instructions

1. **Read the pattern files** to understand code style and conventions
2. **Read the files to modify** (if any) to understand current implementation
3. **Implement the subtask** following the patterns exactly
4. **Run verification** and fix any issues
5. **Commit your changes:**
>>>>>>> upstream/develop
   ```bash
   git add .
   git commit -m "auto-claude: {subtask_id} - {description[:50]}"
   ```
<<<<<<< HEAD
6. **更新计划** - 在 implementation_plan.json 中将此子任务状态设为 "completed"

## 质量检查清单

在标记完成前，验证:
- [ ] 遵循参考文件的模式
- [ ] 没有 console.log/print 调试语句
- [ ] 错误处理已到位
- [ ] 验证通过
- [ ] 提交信息清晰描述变更

## 重要

- 仅关注此子任务 - 不要修改无关代码
- 如果验证失败，在提交前修复它
- 如果遇到阻碍，在 build-progress.txt 中记录
=======
6. **Update the plan** - set this subtask's status to "completed" in implementation_plan.json

## Quality Checklist

Before marking complete, verify:
- [ ] Follows patterns from reference files
- [ ] No console.log/print debugging statements
- [ ] Error handling in place
- [ ] Verification passes
- [ ] Clean commit with descriptive message

## Important

- Focus ONLY on this subtask - don't modify unrelated code
- If verification fails, FIX IT before committing
- If you encounter a blocker, document it in build-progress.txt
>>>>>>> upstream/develop
""")

    # Note: Linear updates are now handled by Python orchestrator via linear_updater.py
    # Agents no longer need to call Linear MCP tools directly

    return "\n".join(sections)


def generate_planner_prompt(spec_dir: Path, project_dir: Path | None = None) -> str:
    """
    Generate the planner prompt (used only once at start).
    This is a simplified version that focuses on plan creation.

    Args:
        spec_dir: Directory containing spec.md
        project_dir: Working directory (for relative paths)

    Returns:
        Planner prompt string
    """
    # Load the full planner prompt from file.
    candidate_dirs = [
        Path(__file__).parent.parent / "prompts",  # current layout
        Path(__file__).parent / "prompts",  # legacy fallback (if any)
    ]
    planner_file = next(
        (
            (candidate_dir / "planner.md")
            for candidate_dir in candidate_dirs
            if (candidate_dir / "planner.md").exists()
        ),
        None,
    )

    if planner_file:
        prompt = planner_file.read_text(encoding="utf-8")
    else:
        prompt = (
            "Read spec.md and create implementation_plan.json with phases and subtasks."
        )

    # Use project_dir for relative paths, or infer from spec_dir
    if project_dir is None:
        # Infer: spec_dir is typically project/auto-claude/specs/XXX
        project_dir = spec_dir.parent.parent.parent

    # Get relative path for spec directory
    relative_spec = get_relative_spec_path(spec_dir, project_dir)

    # Build header with environment context
    header = generate_environment_context(project_dir, spec_dir)

    # Add spec-specific instructions
<<<<<<< HEAD
    header += f"""## SPEC 位置

你的 spec 文件位于: `{relative_spec}/spec.md`

在此 spec 目录中存储所有构建产物:
- `{relative_spec}/implementation_plan.json` - 基于子任务的实现计划
- `{relative_spec}/build-progress.txt` - 进度记录
- `{relative_spec}/init.sh` - 环境设置脚本

项目根目录是你的当前工作目录。在项目根目录中实现代码，
而不是在 spec 目录中。
=======
    header += f"""## SPEC LOCATION

Your spec file is located at: `{relative_spec}/spec.md`

Store all build artifacts in this spec directory:
- `{relative_spec}/implementation_plan.json` - Subtask-based implementation plan
- `{relative_spec}/build-progress.txt` - Progress notes
- `{relative_spec}/init.sh` - Environment setup script

The project root is your current working directory. Implement code in the project root,
not in the spec directory.
>>>>>>> upstream/develop

---

"""
    # Note: Linear task creation and updates are now handled by Python orchestrator
    # via linear_updater.py - agents no longer need Linear instructions in prompts

    return header + prompt


def load_subtask_context(
    spec_dir: Path,
    project_dir: Path,
    subtask: dict,
    max_file_lines: int = 200,
) -> dict:
    """
    Load minimal context needed for a subtask.

    Args:
        spec_dir: Spec directory
        project_dir: Project root
        subtask: The subtask being implemented
        max_file_lines: Maximum lines to include per file

    Returns:
        Dict with file contents and relevant context
    """
    context = {
        "patterns": {},
        "files_to_modify": {},
        "spec_excerpt": None,
    }

    # Load pattern files (truncated)
    for pattern_path in subtask.get("patterns_from", []):
        full_path = project_dir / pattern_path
        if full_path.exists():
            try:
                lines = full_path.read_text(encoding="utf-8").split("\n")
                if len(lines) > max_file_lines:
                    content = "\n".join(lines[:max_file_lines])
                    content += (
<<<<<<< HEAD
                        f"\n\n... (已截断, 还有 {len(lines) - max_file_lines} 行)"
=======
                        f"\n\n... (truncated, {len(lines) - max_file_lines} more lines)"
>>>>>>> upstream/develop
                    )
                else:
                    content = "\n".join(lines)
                context["patterns"][pattern_path] = content
            except Exception:
<<<<<<< HEAD
                context["patterns"][pattern_path] = "(无法读取文件)"
=======
                context["patterns"][pattern_path] = "(Could not read file)"
>>>>>>> upstream/develop

    # Load files to modify (truncated)
    for file_path in subtask.get("files_to_modify", []):
        full_path = project_dir / file_path
        if full_path.exists():
            try:
                lines = full_path.read_text(encoding="utf-8").split("\n")
                if len(lines) > max_file_lines:
                    content = "\n".join(lines[:max_file_lines])
                    content += (
<<<<<<< HEAD
                        f"\n\n... (已截断, 还有 {len(lines) - max_file_lines} 行)"
=======
                        f"\n\n... (truncated, {len(lines) - max_file_lines} more lines)"
>>>>>>> upstream/develop
                    )
                else:
                    content = "\n".join(lines)
                context["files_to_modify"][file_path] = content
            except Exception:
<<<<<<< HEAD
                context["files_to_modify"][file_path] = "(无法读取文件)"
=======
                context["files_to_modify"][file_path] = "(Could not read file)"
>>>>>>> upstream/develop

    return context


def format_context_for_prompt(context: dict) -> str:
    """
    Format loaded context into a prompt section.

    Args:
        context: Dict from load_subtask_context

    Returns:
        Formatted string to append to prompt
    """
    sections = []

    if context.get("patterns"):
<<<<<<< HEAD
        sections.append("## 参考文件 (要遵循的模式)\n")
=======
        sections.append("## Reference Files (Patterns to Follow)\n")
>>>>>>> upstream/develop
        for path, content in context["patterns"].items():
            sections.append(f"### `{path}`\n```\n{content}\n```\n")

    if context.get("files_to_modify"):
<<<<<<< HEAD
        sections.append("## 当前文件内容 (要修改的)\n")
=======
        sections.append("## Current File Contents (To Modify)\n")
>>>>>>> upstream/develop
        for path, content in context["files_to_modify"].items():
            sections.append(f"### `{path}`\n```\n{content}\n```\n")

    return "\n".join(sections)
