"""
Planning and Validation Phase Implementations
==============================================

Phases for implementation planning and final validation.
"""

from typing import TYPE_CHECKING

from task_logger import LogEntryType, LogPhase

from .. import writer
from .models import MAX_RETRIES, PhaseResult

if TYPE_CHECKING:
    pass


class PlanningPhaseMixin:
    """Mixin for planning and validation phase methods."""

    async def phase_planning(self) -> PhaseResult:
        """Create the implementation plan."""
        from ..validate_pkg.auto_fix import auto_fix_plan

        plan_file = self.spec_dir / "implementation_plan.json"

        if plan_file.exists():
            result = self.spec_validator.validate_implementation_plan()
            if result.valid:
                self.ui.print_status(
                    "implementation_plan.json 已存在且有效", "success"
                )
                return PhaseResult("planning", True, [str(plan_file)], [], 0)
            self.ui.print_status("计划存在但无效，正在重新生成...", "warning")

        errors = []

        # Try Python script first (deterministic)
        self.ui.print_status("正在尝试 planner.py（确定性）...", "progress")
        success, output = self._run_script(
            "planner.py", ["--spec-dir", str(self.spec_dir)]
        )

        if success and plan_file.exists():
            result = self.spec_validator.validate_implementation_plan()
            if result.valid:
                self.ui.print_status(
                    "已通过脚本创建有效的 implementation_plan.json", "success"
                )
                stats = writer.get_plan_stats(self.spec_dir)
                if stats:
                    self.task_logger.log(
                        f"实施计划已创建，包含 {stats.get('total_subtasks', 0)} 个子任务",
                        LogEntryType.SUCCESS,
                        LogPhase.PLANNING,
                    )
                return PhaseResult("planning", True, [str(plan_file)], [], 0)
            else:
                if auto_fix_plan(self.spec_dir):
                    result = self.spec_validator.validate_implementation_plan()
                    if result.valid:
                        self.ui.print_status(
                            "已自动修复 implementation_plan.json", "success"
                        )
                        return PhaseResult("planning", True, [str(plan_file)], [], 0)
                errors.append(f"脚本输出无效: {result.errors}")

        # Fall back to agent
        self.ui.print_status("回退到计划代理...", "progress")
        for attempt in range(MAX_RETRIES):
            self.ui.print_status(
                f"正在运行计划代理（尝试 {attempt + 1}）...", "progress"
            )

            success, output = await self.run_agent_fn(
                "planner.md",
                phase_name="planning",
            )

            if success and plan_file.exists():
                result = self.spec_validator.validate_implementation_plan()
                if result.valid:
                    self.ui.print_status(
                        "已通过代理创建有效的 implementation_plan.json", "success"
                    )
                    return PhaseResult("planning", True, [str(plan_file)], [], attempt)
                else:
                    if auto_fix_plan(self.spec_dir):
                        result = self.spec_validator.validate_implementation_plan()
                        if result.valid:
                            self.ui.print_status(
                                "已自动修复 implementation_plan.json", "success"
                            )
                            return PhaseResult(
                                "planning", True, [str(plan_file)], [], attempt
                            )
                    errors.append(f"代理尝试 {attempt + 1}: {result.errors}")
                    self.ui.print_status("计划已创建但无效", "error")
            else:
                errors.append(f"代理尝试 {attempt + 1}: 未创建计划文件")

        return PhaseResult("planning", False, [], errors, MAX_RETRIES)

    async def phase_validation(self) -> PhaseResult:
        """Final validation of all spec files with auto-fix retry."""
        for attempt in range(MAX_RETRIES):
            results = self.spec_validator.validate_all()
            all_valid = all(r.valid for r in results)

            for result in results:
                if result.valid:
                    self.ui.print_status(f"{result.checkpoint}: 通过", "success")
                else:
                    self.ui.print_status(f"{result.checkpoint}: 失败", "error")
                for err in result.errors:
                    print(f"    {self.ui.muted('错误:')} {err}")

            if all_valid:
                print()
                self.ui.print_status("所有验证检查通过", "success")
                return PhaseResult("validation", True, [], [], attempt)

            # If not valid, try to auto-fix with AI agent
            if attempt < MAX_RETRIES - 1:
                print()
                self.ui.print_status(
                    f"正在尝试自动修复（尝试 {attempt + 1}/{MAX_RETRIES - 1}）...",
                    "progress",
                )

                # Collect all errors for the fixer agent
                error_details = []
                for result in results:
                    if not result.valid:
                        error_details.append(
                            f"**{result.checkpoint}** 验证失败:"
                        )
                        for err in result.errors:
                            error_details.append(f"  - {err}")
                        if result.fixes:
                            error_details.append("  建议修复:")
                            for fix in result.fixes:
                                error_details.append(f"    - {fix}")

                context_str = f"""
**规格目录**: {self.spec_dir}

## 需要修复的验证错误

{chr(10).join(error_details)}

## 规格目录中的文件

以下文件存在于规格目录中：
- context.json
- requirements.json
- spec.md
- implementation_plan.json
- project_index.json（如存在）

读取失败的文件，理解错误并修复它们。
"""
                success, output = await self.run_agent_fn(
                    "validation_fixer.md",
                    additional_context=context_str,
                    phase_name="validation",
                )

                if not success:
                    self.ui.print_status("自动修复代理失败", "warning")

        # All retries exhausted
        errors = [f"{r.checkpoint}: {err}" for r in results for err in r.errors]
        return PhaseResult("validation", False, [], errors, MAX_RETRIES)
