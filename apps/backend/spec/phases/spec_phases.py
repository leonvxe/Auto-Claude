"""
Spec Writing and Critique Phase Implementations
================================================

Phases for spec document creation and quality assurance.
"""

import json
from pathlib import Path

from .. import validator, writer
from ..discovery import get_project_index_stats
from .models import MAX_RETRIES, PhaseResult


def _is_greenfield_project(spec_dir: Path) -> bool:
    """Check if the project is empty/greenfield (0 discovered files)."""
    stats = get_project_index_stats(spec_dir)
    if not stats:
        return False  # Can't determine - don't assume greenfield
    return stats.get("file_count", 0) == 0


def _greenfield_context() -> str:
    """Return additional context for greenfield/empty projects."""
    return """
**绿地项目**：这是一个空项目或新项目，没有现有代码。
没有现有文件可供参考或修改。你正在从零开始创建一切。

调整你的方法：
- 不要引用现有的文件、模式或代码结构
- 专注于需要创建的内容，而非修改
- 定义初始项目结构、文件和目录
- 指定要安装的技术栈、框架和依赖项
- 提供新项目的设置说明
- 对于"要修改的文件"和"要参考的文件"部分，改为列出要创建的文件
- 对于"要遵循的模式"，描述行业最佳实践而非现有代码
"""


class SpecPhaseMixin:
    """Mixin for spec writing and critique phase methods."""

    def _check_and_log_greenfield(self) -> bool:
        """Check if the project is greenfield and log if so.

        Returns:
            True if the project is greenfield (no existing files).
        """
        is_greenfield = _is_greenfield_project(self.spec_dir)
        if is_greenfield:
            self.ui.print_status(
                "检测到绿地项目 - 为新项目调整规格", "info"
            )
        return is_greenfield

    async def phase_quick_spec(self) -> PhaseResult:
        """Quick spec for simple tasks - combines context and spec in one step."""
        spec_file = self.spec_dir / "spec.md"
        plan_file = self.spec_dir / "implementation_plan.json"

        if spec_file.exists() and plan_file.exists():
            self.ui.print_status("快速规格已存在", "success")
            return PhaseResult(
                "quick_spec", True, [str(spec_file), str(plan_file)], [], 0
            )

        is_greenfield = self._check_and_log_greenfield()

        errors = []
        for attempt in range(MAX_RETRIES):
            self.ui.print_status(
                f"正在运行快速规格代理（尝试 {attempt + 1}）...", "progress"
            )

            context_str = f"""
**Task**: {self.task_description}
**Spec Directory**: {self.spec_dir}
**Complexity**: SIMPLE (1-2 files expected)

This is a SIMPLE task. Create a minimal spec and implementation plan directly.
No research or extensive analysis needed.
{_greenfield_context() if is_greenfield else ""}
Create:
1. A concise spec.md with just the essential sections
2. A simple implementation_plan.json with 1-2 subtasks
"""
            success, output = await self.run_agent_fn(
                "spec_quick.md",
                additional_context=context_str,
                phase_name="quick_spec",
            )

            if success and spec_file.exists():
                # Create minimal plan if agent didn't
                if not plan_file.exists():
                    writer.create_minimal_plan(self.spec_dir, self.task_description)

                self.ui.print_status("快速规格已创建", "success")
                return PhaseResult(
                    "quick_spec", True, [str(spec_file), str(plan_file)], [], attempt
                )

            errors.append(f"尝试 {attempt + 1}: 快速规格代理失败")

        return PhaseResult("quick_spec", False, [], errors, MAX_RETRIES)

    async def phase_spec_writing(self) -> PhaseResult:
        """Write the spec.md document."""
        spec_file = self.spec_dir / "spec.md"

        if spec_file.exists():
            result = self.spec_validator.validate_spec_document()
            if result.valid:
                self.ui.print_status("spec.md 已存在且有效", "success")
                return PhaseResult("spec_writing", True, [str(spec_file)], [], 0)
            self.ui.print_status(
                "spec.md 存在但有问题，正在重新生成...", "warning"
            )

        is_greenfield = self._check_and_log_greenfield()
        greenfield_ctx = _greenfield_context() if is_greenfield else ""

        errors = []
        for attempt in range(MAX_RETRIES):
            self.ui.print_status(
                f"正在运行规格编写器（尝试 {attempt + 1}）...", "progress"
            )

            success, output = await self.run_agent_fn(
                "spec_writer.md",
                additional_context=greenfield_ctx,
                phase_name="spec_writing",
            )

            if success and spec_file.exists():
                result = self.spec_validator.validate_spec_document()
                if result.valid:
                    self.ui.print_status("已创建有效的 spec.md", "success")
                    return PhaseResult(
                        "spec_writing", True, [str(spec_file)], [], attempt
                    )
                else:
                    errors.append(
                        f"尝试 {attempt + 1}: 规格无效 - {result.errors}"
                    )
                    self.ui.print_status(
                        f"规格已创建但无效: {result.errors}", "error"
                    )
            else:
                errors.append(f"尝试 {attempt + 1}: 代理未创建 spec.md")

        return PhaseResult("spec_writing", False, [], errors, MAX_RETRIES)

    async def phase_self_critique(self) -> PhaseResult:
        """Self-critique the spec using extended thinking."""
        spec_file = self.spec_dir / "spec.md"
        research_file = self.spec_dir / "research.json"
        critique_file = self.spec_dir / "critique_report.json"

        if not spec_file.exists():
            self.ui.print_status("没有 spec.md 可供检查", "error")
            return PhaseResult(
                "self_critique", False, [], ["spec.md does not exist"], 0
            )

        if critique_file.exists():
            with open(critique_file, encoding="utf-8") as f:
                critique = json.load(f)
                if critique.get("issues_fixed", False) or critique.get(
                    "no_issues_found", False
                ):
                    self.ui.print_status("自检已完成", "success")
                    return PhaseResult(
                        "self_critique", True, [str(critique_file)], [], 0
                    )

        errors = []
        for attempt in range(MAX_RETRIES):
            self.ui.print_status(
                f"正在运行自检代理（尝试 {attempt + 1}）...", "progress"
            )

            context_str = f"""
**Spec File**: {spec_file}
**Research File**: {research_file}
**Critique Output**: {critique_file}

Use EXTENDED THINKING (ultrathink) to deeply analyze the spec.md:

1. **Technical Accuracy**: Do code examples match the research findings?
2. **Completeness**: Are all requirements covered? Edge cases handled?
3. **Consistency**: Do package names, APIs, and patterns match throughout?
4. **Feasibility**: Is the implementation approach realistic?

For each issue found:
- Fix it directly in spec.md
- Document what was fixed in critique_report.json

Output critique_report.json with:
{{
  "issues_found": [...],
  "issues_fixed": true/false,
  "no_issues_found": true/false,
  "critique_summary": "..."
}}
"""
            success, output = await self.run_agent_fn(
                "spec_critic.md",
                additional_context=context_str,
                phase_name="self_critique",
            )

            if success:
                if not critique_file.exists():
                    validator.create_minimal_critique(
                        self.spec_dir,
                        reason="Agent completed without explicit issues",
                    )

                result = self.spec_validator.validate_spec_document()
                if result.valid:
                    self.ui.print_status(
                        "自检完成，规格有效", "success"
                    )
                    return PhaseResult(
                        "self_critique", True, [str(critique_file)], [], attempt
                    )
                else:
                    self.ui.print_status(
                        f"自检后规格仍无效: {result.errors}", "warning"
                    )
                    errors.append(
                        f"尝试 {attempt + 1}: 自检后规格仍无效"
                    )
            else:
                errors.append(f"尝试 {attempt + 1}: 自检代理失败")

        validator.create_minimal_critique(
            self.spec_dir,
            reason="自检在重试后失败",
        )
        return PhaseResult(
            "self_critique", True, [str(critique_file)], errors, MAX_RETRIES
        )
