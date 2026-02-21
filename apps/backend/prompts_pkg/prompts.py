"""
Prompt Loading Utilities
========================

Functions for loading agent prompts from markdown files.
Supports dynamic prompt assembly based on project type for context optimization.
"""

import json
import os
import re
import subprocess
from pathlib import Path

from .project_context import (
    detect_project_capabilities,
    get_mcp_tools_for_project,
    load_project_index,
)


def _validate_branch_name(branch: str | None) -> str | None:
    """
    Validate a git branch name for safety and correctness.

    Args:
        branch: The branch name to validate

    Returns:
        The validated branch name, or None if invalid
    """
    if not branch or not isinstance(branch, str):
        return None

    # Trim whitespace
    branch = branch.strip()

    # Reject empty or whitespace-only strings
    if not branch:
        return None

    # Enforce maximum length (git refs can be long, but 255 is reasonable)
    if len(branch) > 255:
        return None

    # Require at least one alphanumeric character
    if not any(c.isalnum() for c in branch):
        return None

    # Only allow common git-ref characters: letters, numbers, ., _, -, /
    # This prevents prompt injection and other security issues
    if not re.match(r"^[A-Za-z0-9._/-]+$", branch):
        return None

    # Reject suspicious patterns that could be prompt injection attempts
    # (newlines, control characters are already blocked by the regex above)

    return branch


def get_base_branch_from_metadata(spec_dir: Path) -> str | None:
    """
    Read baseBranch from task_metadata.json if it exists.

    Args:
        spec_dir: Directory containing the spec files

    Returns:
        The baseBranch from metadata, or None if not found or invalid
    """
    metadata_path = spec_dir / "task_metadata.json"
    if metadata_path.exists():
        try:
            with open(metadata_path, encoding="utf-8") as f:
                metadata = json.load(f)
                base_branch = metadata.get("baseBranch")
                # Validate the branch name before returning
                return _validate_branch_name(base_branch)
        except (json.JSONDecodeError, OSError):
            pass
    return None


def get_use_local_branch_from_metadata(spec_dir: Path) -> bool:
    """
    Read useLocalBranch from task_metadata.json if it exists.

    When True, the worktree should be created from the local branch directly
    instead of preferring origin/branch. This preserves gitignored files
    (.env, configs) that may not exist on the remote.

    Args:
        spec_dir: Directory containing the spec files

    Returns:
        True if useLocalBranch is set in metadata, False otherwise
    """
    metadata_path = spec_dir / "task_metadata.json"
    if metadata_path.exists():
        try:
            with open(metadata_path, encoding="utf-8") as f:
                metadata = json.load(f)
                return bool(metadata.get("useLocalBranch", False))
        except (json.JSONDecodeError, OSError):
            pass
    return False


# Alias for backwards compatibility (internal use)
_get_base_branch_from_metadata = get_base_branch_from_metadata


def _detect_base_branch(spec_dir: Path, project_dir: Path) -> str:
    """
    Detect the base branch for a project/task.

    Priority order:
    1. baseBranch from task_metadata.json (task-level override)
    2. DEFAULT_BRANCH environment variable
    3. Auto-detect main/master/develop (if they exist in git)
    4. Fall back to "main"

    Args:
        spec_dir: Directory containing the spec files
        project_dir: Project root directory

    Returns:
        The detected base branch name
    """
    # 1. Check task_metadata.json for task-specific baseBranch
    metadata_branch = _get_base_branch_from_metadata(spec_dir)
    if metadata_branch:
        return metadata_branch

    # 2. Check for DEFAULT_BRANCH env var
    env_branch = _validate_branch_name(os.getenv("DEFAULT_BRANCH"))
    if env_branch:
        # Verify the branch exists (with timeout to prevent hanging)
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--verify", env_branch],
                cwd=project_dir,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=3,
            )
            if result.returncode == 0:
                return env_branch
        except subprocess.TimeoutExpired:
            # Treat timeout as branch verification failure
            pass

    # 3. Auto-detect main/master/develop
    for branch in ["main", "master", "develop"]:
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--verify", branch],
                cwd=project_dir,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=3,
            )
            if result.returncode == 0:
                return branch
        except subprocess.TimeoutExpired:
            # Treat timeout as branch verification failure, try next branch
            continue

    # 4. Fall back to "main"
    return "main"


# Directory containing prompt files
# prompts/ is a sibling directory of prompts_pkg/, so go up one level first
PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


def get_planner_prompt(spec_dir: Path) -> str:
    """
    Load the planner agent prompt with spec path injected.
    The planner creates subtask-based implementation plans.

    Args:
        spec_dir: Directory containing the spec.md file

    Returns:
        The planner prompt content with spec path
    """
    prompt_file = PROMPTS_DIR / "planner.md"

    if not prompt_file.exists():
        raise FileNotFoundError(
            f"Planner prompt not found at {prompt_file}\n"
            "Make sure the auto-claude/prompts/planner.md file exists."
        )

    prompt = prompt_file.read_text(encoding="utf-8")

    # 注入规格目录信息到开头
    spec_context = f"""## 规格说明位置

你的规格文件位于：`{spec_dir}/spec.md`

🚨 致命文件创建指令 🚨

你必须使用 Write 工具在规格目录中创建以下文件：
- `{spec_dir}/implementation_plan.json` - 基于子任务的实施计划（使用写工具！）
- `{spec_dir}/build-progress.txt` - 进度记录（使用写工具！）
- `{spec_dir}/init.sh` - 环境初始化脚本（使用写工具！）

不要仅描述这些文件应包含什么内容。你必须实际调用 Write 工具，
提供文件路径和完整内容来创建它们。

项目根目录是 auto-claude/ 的父目录。代码应在项目根目录实施，而非规格目录。

---

"""
    return spec_context + prompt


def get_coding_prompt(spec_dir: Path) -> str:
    """
    Load the coding agent prompt with spec path injected.

    Args:
        spec_dir: Directory containing the spec.md and implementation_plan.json

    Returns:
        The coding agent prompt content with spec path
    """
    prompt_file = PROMPTS_DIR / "coder.md"

    if not prompt_file.exists():
        raise FileNotFoundError(
            f"Coding prompt not found at {prompt_file}\n"
            "Make sure the auto-claude/prompts/coder.md file exists."
        )

    prompt = prompt_file.read_text(encoding="utf-8")

    spec_context = f"""## 规格说明位置

你的规格和进度文件位于：
- 规格：`{spec_dir}/spec.md`
- 实施计划：`{spec_dir}/implementation_plan.json`
- 进度记录：`{spec_dir}/build-progress.txt`
- 恢复上下文：`{spec_dir}/memory/attempt_history.json`

项目根目录是 auto-claude/ 的父目录。所有代码写入项目根目录，而非规格目录。

---

"""

    # Check for recovery context (stuck subtasks, retry hints)
    recovery_context = _get_recovery_context(spec_dir)
    if recovery_context:
        spec_context += recovery_context

    # Check for human input file
    human_input_file = spec_dir / "HUMAN_INPUT.md"
    if human_input_file.exists():
        human_input = human_input_file.read_text(encoding="utf-8").strip()
        if human_input:
            spec_context += f"""## 人工输入（首先阅读！）

人类已为你留下指令。仔细阅读并遵循：

{human_input}

处理此输入后，你可以删除或清空 HUMAN_INPUT.md 文件。

---

"""

    return spec_context + prompt


def _get_recovery_context(spec_dir: Path) -> str:
    """
    Get recovery context if there are failed attempts or stuck subtasks.

    Args:
        spec_dir: Spec directory containing memory/

    Returns:
        Recovery context string or empty string
    """
    import json

    attempt_history_file = spec_dir / "memory" / "attempt_history.json"

    if not attempt_history_file.exists():
        return ""

    try:
        with open(attempt_history_file, encoding="utf-8") as f:
            history = json.load(f)

        # Check for stuck subtasks
        stuck_subtasks = history.get("stuck_subtasks", [])
        if stuck_subtasks:
            context = """## ⚠️ 恢复警报 - 检测到卡住的子任务

部分子任务已多次尝试但未成功。这些子任务需要：
- 完全不同的方法
- 可能需要更简单的实现
- 若不可行则升级给人工处理

卡住的子任务：
"""
            for stuck in stuck_subtasks:
                context += f"- {stuck['subtask_id']}: {stuck['reason']} ({stuck['attempt_count']} attempts)\n"

            context += "\n在处理任何子任务前，查看 memory/attempt_history.json 了解之前的尝试！\n\n---\n\n"
            return context

        # Check for subtasks with multiple attempts
        subtasks_with_retries = []
        for subtask_id, subtask_data in history.get("subtasks", {}).items():
            attempts = subtask_data.get("attempts", [])
            if len(attempts) > 1 and subtask_data.get("status") != "completed":
                subtasks_with_retries.append((subtask_id, len(attempts)))

        if subtasks_with_retries:
            context = """## ⚠️ 恢复上下文 - 重试提醒

部分子任务之前已被尝试过。处理这些时：
1. 阅读 memory/attempt_history.json 了解具体子任务
2. 查看之前尝试过的方法
3. 使用不同的方法

有先前尝试的子任务：
"""
            for subtask_id, attempt_count in subtasks_with_retries:
                context += f"- {subtask_id}: {attempt_count} attempts\n"

            context += "\n---\n\n"
            return context

        return ""

    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return ""


def get_followup_planner_prompt(spec_dir: Path) -> str:
    """
    Load the follow-up planner agent prompt with spec path and key files injected.
    The follow-up planner adds new subtasks to an existing completed implementation plan.

    Args:
        spec_dir: Directory containing the completed spec and implementation_plan.json

    Returns:
        The follow-up planner prompt content with paths injected
    """
    prompt_file = PROMPTS_DIR / "followup_planner.md"

    if not prompt_file.exists():
        raise FileNotFoundError(
            f"Follow-up planner prompt not found at {prompt_file}\n"
            "Make sure the auto-claude/prompts/followup_planner.md file exists."
        )

    prompt = prompt_file.read_text(encoding="utf-8")

    # Inject spec directory information at the beginning
    spec_context = f"""## 规格说明位置（跟进模式）

你正在为已完成的规格添加跟进工作。

**此规格目录中的关键文件：**
- 规格：`{spec_dir}/spec.md`
- 跟进请求：`{spec_dir}/FOLLOWUP_REQUEST.md`（首先阅读此文件！）
- 实施计划：`{spec_dir}/implementation_plan.json`（追加到此文件，不要替换）
- 进度记录：`{spec_dir}/build-progress.txt`
- 上下文：`{spec_dir}/context.json`
- 记忆：`{spec_dir}/memory/`

**重要路径：**
- 规格目录：`{spec_dir}`
- 项目根目录：auto-claude/ 的父目录（代码应在此实施）

**你的任务：**
1. 阅读 `{spec_dir}/FOLLOWUP_REQUEST.md` 了解要添加的内容
2. 阅读 `{spec_dir}/implementation_plan.json` 查看现有的阶段/子任务
3. 将新阶段和待处理的子任务添加到现有计划中
4. 保留所有现有子任务及其状态

---

"""
    return spec_context + prompt


def is_first_run(spec_dir: Path) -> bool:
    """
    Check if this is the first run (no valid implementation plan with subtasks exists yet).

    The spec runner may create a skeleton implementation_plan.json with empty phases.
    This function checks for actual phases with subtasks, not just file existence.

    Args:
        spec_dir: Directory containing spec files

    Returns:
        True if implementation_plan.json doesn't exist or has no subtasks
    """
    plan_file = spec_dir / "implementation_plan.json"

    if not plan_file.exists():
        return True

    try:
        with open(plan_file, encoding="utf-8") as f:
            plan = json.load(f)

        # Check if there are any phases with subtasks
        phases = plan.get("phases", [])
        if not phases:
            return True

        # Check if any phase has subtasks
        total_subtasks = sum(len(phase.get("subtasks", [])) for phase in phases)
        return total_subtasks == 0
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        # If we can't read the file, treat as first run
        return True


def _load_prompt_file(filename: str) -> str:
    """
    Load a prompt file from the prompts directory.

    Args:
        filename: Relative path to prompt file (e.g., "qa_reviewer.md" or "mcp_tools/electron_validation.md")

    Returns:
        Content of the prompt file

    Raises:
        FileNotFoundError: If prompt file doesn't exist
    """
    prompt_file = PROMPTS_DIR / filename
    if not prompt_file.exists():
        raise FileNotFoundError(f"Prompt file not found: {prompt_file}")
    return prompt_file.read_text(encoding="utf-8")


def get_qa_reviewer_prompt(spec_dir: Path, project_dir: Path) -> str:
    """
    Load the QA reviewer prompt with project-specific MCP tools dynamically injected.

    This function:
    1. Loads the base QA reviewer prompt
    2. Detects project capabilities from project_index.json
    3. Injects only relevant MCP tool documentation (Electron, Puppeteer, DB, API)
    4. Detects and injects the correct base branch for git comparisons

    This saves context window by excluding irrelevant tool docs.
    For example, a CLI Python project won't get Electron validation docs.

    Args:
        spec_dir: Directory containing the spec files
        project_dir: Root directory of the project

    Returns:
        The QA reviewer prompt with project-specific tools injected
    """
    # Detect the base branch for this task (from task_metadata.json or auto-detect)
    base_branch = _detect_base_branch(spec_dir, project_dir)

    # Load base QA reviewer prompt
    base_prompt = _load_prompt_file("qa_reviewer.md")

    # Replace {{BASE_BRANCH}} placeholder with the actual base branch
    base_prompt = base_prompt.replace("{{BASE_BRANCH}}", base_branch)

    # Load project index and detect capabilities
    project_index = load_project_index(project_dir)
    capabilities = detect_project_capabilities(project_index)

    # Get list of MCP tool doc files to include
    mcp_tool_files = get_mcp_tools_for_project(capabilities)

    # Load and assemble MCP tool sections
    mcp_sections = []
    for tool_file in mcp_tool_files:
        try:
            section = _load_prompt_file(tool_file)
            mcp_sections.append(section)
        except FileNotFoundError:
            # Skip missing files gracefully
            pass

    # 注入规格上下文到开头
    spec_context = f"""## 规格说明位置

你的规格和进度文件位于：
- 规格：`{spec_dir}/spec.md`
- 实施计划：`{spec_dir}/implementation_plan.json`
- 进度记录：`{spec_dir}/build-progress.txt`
- QA 报告输出：`{spec_dir}/qa_report.md`
- 修复请求输出：`{spec_dir}/QA_FIX_REQUEST.md`

项目根目录是：`{project_dir}`

## Git 分支配置

**用于对比的基础分支：**`{base_branch}`

检查无关变更时，使用三点差异语法：
```bash
git diff {base_branch}...HEAD --name-status
```

这仅显示规格分支从 `{base_branch}` 分离后所做的变更。

---

## 检测到的项目能力

"""

    # 添加能力摘要作为验证要求表格
    active_caps = [k for k, v in capabilities.items() if v]
    if active_caps:
        spec_context += "基于项目分析，以下验证要求适用：\n\n"
        spec_context += "| 能力 | 已检测 | 验证要求 |\n"
        spec_context += "|------|--------|----------|\n"

        # 注意：键必须与 project_context.py 中 detect_project_capabilities() 返回的键匹配。
        # 如果在那里添加了新能力，请更新此字典以避免静默遗漏。
        cap_requirements = {
            "is_electron": (
                "Electron 桌面应用",
                "UI 变更需要 Electron MCP 视觉验证（截图）",
            ),
            "is_web_frontend": (
                "Web 前端",
                "UI 变更需要浏览器视觉验证（截图）",
            ),
            "is_tauri": ("Tauri 桌面应用", "UI 变更需要视觉验证"),
            "is_expo": (
                "Expo 移动应用",
                "UI 变更需要设备/模拟器验证",
            ),
            "is_react_native": (
                "React Native 应用",
                "UI 变更需要设备/模拟器验证",
            ),
            "is_nextjs": ("Next.js 应用", "页面变更需要浏览器验证"),
            "is_nuxt": ("Nuxt 应用", "页面变更需要浏览器验证"),
            "has_api": ("API 端点", "端点变更需要 API 测试"),
            "has_database": (
                "数据库",
                "架构变更需要迁移验证",
            ),
        }

        for cap_key in active_caps:
            if cap_key in cap_requirements:
                name, req = cap_requirements[cap_key]
                spec_context += f"| {name} | YES | {req} |\n"

        spec_context += "\n"

        # Inject startup commands from project_index services
        # Handle both dict format (services by name) and list format
        services = project_index.get("services", {})
        if isinstance(services, dict):
            services_iter = services.items()
        elif isinstance(services, list):
            services_iter = (
                (svc.get("name", f"service-{i}"), svc)
                for i, svc in enumerate(services)
                if isinstance(svc, dict)
            )
        else:
            services_iter = iter([])
        for svc_name, svc in services_iter:
            svc_scripts = svc.get("scripts", {})
            dev_cmd = svc.get("dev_command", "")
            if svc_scripts or dev_cmd:
                spec_context += f"**{svc_name} 服务命令：**\n"
                if dev_cmd:
                    spec_context += f"- 开发服务器：`{dev_cmd}`\n"
                # 专门提取调试/MCP 脚本
                debug_scripts = {
                    k: v
                    for k, v in svc_scripts.items()
                    if any(term in k for term in ("debug", "mcp", "test", "e2e"))
                }
                if debug_scripts:
                    pkg_mgr = svc.get("package_manager", "npm")
                    for script_name, script_cmd in debug_scripts.items():
                        spec_context += f"- {script_name}: `{pkg_mgr} run {script_name}` ({script_cmd})\n"
                spec_context += "\n"

        spec_context += "将 git diff 中的变更文件与这些能力匹配，以确定哪些验证阶段是强制的。\n\n"
    else:
        spec_context += (
            "未检测到特殊项目能力。使用标准验证。\n\n"
        )

    spec_context += "---\n\n"

    # Find injection point in base prompt (after PHASE 4, before PHASE 5)
    injection_marker = (
        "<!-- PROJECT-SPECIFIC VALIDATION TOOLS WILL BE INJECTED HERE -->"
    )

    if mcp_sections and injection_marker in base_prompt:
        # 用实际 MCP 工具段替换标记
        mcp_content = "\n\n---\n\n## 项目专属验证工具\n\n"
        mcp_content += "以下验证工具基于你的项目类型可用：\n\n"
        mcp_content += "\n\n---\n\n".join(mcp_sections)
        mcp_content += "\n\n---\n"

        # 替换多行标记注释块
        marker_pattern = r"<!-- PROJECT-SPECIFIC VALIDATION TOOLS WILL BE INJECTED HERE -->.*?<!-- - API validation \(for projects with API endpoints\) -->"
        base_prompt = re.sub(marker_pattern, mcp_content, base_prompt, flags=re.DOTALL)
    elif mcp_sections:
        # 备用：若未找到标记则追加到末尾
        base_prompt += "\n\n---\n\n## 项目专属验证工具\n\n"
        base_prompt += "\n\n---\n\n".join(mcp_sections)

    return spec_context + base_prompt


def get_qa_fixer_prompt(spec_dir: Path, project_dir: Path) -> str:
    """
    Load the QA fixer prompt with spec paths injected.

    Args:
        spec_dir: Directory containing the spec files
        project_dir: Root directory of the project

    Returns:
        The QA fixer prompt content with paths injected
    """
    base_prompt = _load_prompt_file("qa_fixer.md")

    spec_context = f"""## 规格说明位置

你的规格和进度文件位于：
- 规格：`{spec_dir}/spec.md`
- 实施计划：`{spec_dir}/implementation_plan.json`
- QA 修复请求：`{spec_dir}/QA_FIX_REQUEST.md`（首先阅读！）
- QA 报告：`{spec_dir}/qa_report.md`

项目根目录是：`{project_dir}`

---

"""
    return spec_context + base_prompt
