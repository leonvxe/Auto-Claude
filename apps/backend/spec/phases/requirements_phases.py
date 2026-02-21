"""
Requirements and Research Phase Implementations
================================================

Phases for requirements gathering, historical context, and research.
"""

import json
from datetime import datetime
from typing import TYPE_CHECKING

from task_logger import LogEntryType, LogPhase

from .. import requirements, validator
from .models import MAX_RETRIES, PhaseResult

if TYPE_CHECKING:
    pass


class RequirementsPhaseMixin:
    """Mixin for requirements and research phase methods."""

    async def phase_historical_context(self) -> PhaseResult:
        """Retrieve historical context from Graphiti knowledge graph (if enabled)."""
        from graphiti_providers import get_graph_hints, is_graphiti_enabled

        hints_file = self.spec_dir / "graph_hints.json"

        if hints_file.exists():
            self.ui.print_status("graph_hints.json 已存在", "success")
            self.task_logger.log(
                "历史上下文已可用",
                LogEntryType.SUCCESS,
                LogPhase.PLANNING,
            )
            return PhaseResult("historical_context", True, [str(hints_file)], [], 0)

        if not is_graphiti_enabled():
            self.ui.print_status(
                "Graphiti 未启用，跳过历史上下文", "info"
            )
            self.task_logger.log(
                "知识图谱未配置，跳过",
                LogEntryType.INFO,
                LogPhase.PLANNING,
            )
            validator.create_empty_hints(
                self.spec_dir,
                enabled=False,
                reason="Graphiti not configured",
            )
            return PhaseResult("historical_context", True, [str(hints_file)], [], 0)

        # Get graph hints for this task
        task_query = self.task_description or ""

        # If we have requirements, use the full task description
        req = requirements.load_requirements(self.spec_dir)
        if req:
            task_query = req.get("task_description", task_query)

        if not task_query:
            self.ui.print_status(
                "无任务描述用于图谱查询，跳过", "warning"
            )
            validator.create_empty_hints(
                self.spec_dir,
                enabled=True,
                reason="No task description available",
            )
            return PhaseResult("historical_context", True, [str(hints_file)], [], 0)

        self.ui.print_status("正在查询 Graphiti 知识图谱...", "progress")
        self.task_logger.log(
            "正在搜索知识图谱中的相关上下文...",
            LogEntryType.INFO,
            LogPhase.PLANNING,
        )

        try:
            hints = await get_graph_hints(
                query=task_query,
                project_id=str(self.project_dir),
                max_results=10,
            )

            # Save hints to file
            with open(hints_file, "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "enabled": True,
                        "query": task_query,
                        "hints": hints,
                        "hint_count": len(hints),
                        "created_at": datetime.now().isoformat(),
                    },
                    f,
                    indent=2,
                )

            if hints:
                self.ui.print_status(f"检索到 {len(hints)} 个图谱提示", "success")
                self.task_logger.log(
                    f"从历史会话中找到 {len(hints)} 个相关见解",
                    LogEntryType.SUCCESS,
                    LogPhase.PLANNING,
                )
            else:
                self.ui.print_status("未找到相关图谱提示", "info")

            return PhaseResult("historical_context", True, [str(hints_file)], [], 0)

        except Exception as e:
            self.ui.print_status(f"图谱查询失败: {e}", "warning")
            validator.create_empty_hints(
                self.spec_dir,
                enabled=True,
                reason=f"Error: {str(e)}",
            )
            return PhaseResult(
                "historical_context", True, [str(hints_file)], [str(e)], 0
            )

    async def phase_requirements(self, interactive: bool = True) -> PhaseResult:
        """Gather requirements from user or task description."""
        requirements_file = self.spec_dir / "requirements.json"

        if requirements_file.exists():
            self.ui.print_status("requirements.json 已存在", "success")
            return PhaseResult("requirements", True, [str(requirements_file)], [], 0)

        # Non-interactive mode with task description
        if self.task_description and not interactive:
            req = requirements.create_requirements_from_task(self.task_description)
            requirements.save_requirements(self.spec_dir, req)
            self.ui.print_status(
                "已从任务描述创建 requirements.json", "success"
            )
            task_preview = (
                self.task_description[:100] + "..."
                if len(self.task_description) > 100
                else self.task_description
            )
            self.task_logger.log(
                f"任务: {task_preview}",
                LogEntryType.SUCCESS,
                LogPhase.PLANNING,
            )
            return PhaseResult("requirements", True, [str(requirements_file)], [], 0)

        # Interactive mode
        if interactive:
            try:
                self.task_logger.log(
                    "正在交互式收集需求...",
                    LogEntryType.INFO,
                    LogPhase.PLANNING,
                )
                req = requirements.gather_requirements_interactively(self.ui)

                # Update task description for subsequent phases
                self.task_description = req["task_description"]

                requirements.save_requirements(self.spec_dir, req)
                self.ui.print_status("已创建 requirements.json", "success")
                return PhaseResult(
                    "requirements", True, [str(requirements_file)], [], 0
                )
            except (KeyboardInterrupt, EOFError):
                print()
                self.ui.print_status("需求收集已取消", "warning")
                return PhaseResult("requirements", False, [], ["User cancelled"], 0)

        # Fallback: create minimal requirements
        req = requirements.create_requirements_from_task(
            self.task_description or "Unknown task"
        )
        requirements.save_requirements(self.spec_dir, req)
        self.ui.print_status("已创建最小 requirements.json", "success")
        return PhaseResult("requirements", True, [str(requirements_file)], [], 0)

    async def phase_research(self) -> PhaseResult:
        """Research external integrations and validate assumptions."""
        research_file = self.spec_dir / "research.json"
        requirements_file = self.spec_dir / "requirements.json"

        if research_file.exists():
            self.ui.print_status("research.json 已存在", "success")
            return PhaseResult("research", True, [str(research_file)], [], 0)

        if not requirements_file.exists():
            self.ui.print_status(
                "缺少 requirements.json - 跳过研究阶段", "warning"
            )
            validator.create_minimal_research(
                self.spec_dir,
                reason="No requirements file available",
            )
            return PhaseResult("research", True, [str(research_file)], [], 0)

        errors = []
        for attempt in range(MAX_RETRIES):
            self.ui.print_status(
                f"正在运行研究代理（尝试 {attempt + 1}）...", "progress"
            )

            context_str = f"""
**需求文件**: {requirements_file}
**研究输出**: {research_file}

读取 requirements.json 以了解需要哪些集成/库。
研究每个外部依赖以验证：
- 正确的包名称
- 实际的 API 模式
- 配置要求
- 已知问题或陷阱

将研究结果输出到 research.json。
"""
            success, output = await self.run_agent_fn(
                "spec_researcher.md",
                additional_context=context_str,
                phase_name="research",
            )

            if success and research_file.exists():
                self.ui.print_status("已创建 research.json", "success")
                return PhaseResult("research", True, [str(research_file)], [], attempt)

            if success and not research_file.exists():
                validator.create_minimal_research(
                    self.spec_dir,
                    reason="Agent completed but created no findings",
                )
                return PhaseResult("research", True, [str(research_file)], [], attempt)

            errors.append(f"尝试 {attempt + 1}: 研究代理失败")

        validator.create_minimal_research(
            self.spec_dir,
            reason="研究代理在重试后失败",
        )
        return PhaseResult("research", True, [str(research_file)], errors, MAX_RETRIES)
