"""
Markdown formatting for pre-implementation checklists.
"""

from .models import PreImplementationChecklist


class ChecklistFormatter:
    """Formats checklists as markdown for agent consumption."""

    @staticmethod
    def format_markdown(checklist: PreImplementationChecklist) -> str:
        """
        Format checklist as markdown for agent consumption.

        Args:
            checklist: PreImplementationChecklist to format

        Returns:
            Markdown-formatted checklist string
        """
        lines = []

        lines.append(
            f"## 实施前检查清单: {checklist.subtask_description}"
        )
        lines.append("")

        # Predicted issues
        if checklist.predicted_issues:
            lines.extend(ChecklistFormatter._format_predicted_issues(checklist))

        # Patterns to follow
        if checklist.patterns_to_follow:
            lines.extend(ChecklistFormatter._format_patterns(checklist))

        # Known gotchas
        if checklist.common_mistakes:
            lines.extend(ChecklistFormatter._format_gotchas(checklist))

        # Files to reference
        if checklist.files_to_reference:
            lines.extend(ChecklistFormatter._format_files_to_reference(checklist))

        # Verification reminders
        if checklist.verification_reminders:
            lines.extend(ChecklistFormatter._format_verification_reminders(checklist))

        # Pre-implementation checklist
        lines.extend(ChecklistFormatter._format_pre_start_checklist())

        return "\n".join(lines)

    @staticmethod
    def _format_predicted_issues(checklist: PreImplementationChecklist) -> list[str]:
        """Format predicted issues section."""
        lines = []
        lines.append("### 预测问题（基于类似工作）")
        lines.append("")
        lines.append("| 问题 | 可能性 | 预防措施 |")
        lines.append("|------|--------|----------|")

        for issue in checklist.predicted_issues:
            # Escape pipe characters in content
            desc = issue.description.replace("|", "\\|")
            prev = issue.prevention.replace("|", "\\|")
            lines.append(f"| {desc} | {issue.likelihood.capitalize()} | {prev} |")

        lines.append("")
        return lines

    @staticmethod
    def _format_patterns(checklist: PreImplementationChecklist) -> list[str]:
        """Format patterns to follow section."""
        lines = []
        lines.append("### 遵循的模式")
        lines.append("")
        lines.append("来自之前的会话和代码库分析：")
        for pattern in checklist.patterns_to_follow:
            lines.append(f"- {pattern}")
        lines.append("")
        return lines

    @staticmethod
    def _format_gotchas(checklist: PreImplementationChecklist) -> list[str]:
        """Format known gotchas section."""
        lines = []
        lines.append("### 此代码库中的已知陷阱")
        lines.append("")
        lines.append("来自 memory/gotchas.md：")
        for gotcha in checklist.common_mistakes:
            lines.append(f"- [ ] {gotcha}")
        lines.append("")
        return lines

    @staticmethod
    def _format_files_to_reference(
        checklist: PreImplementationChecklist,
    ) -> list[str]:
        """Format files to reference section."""
        lines = []
        lines.append("### 参考文件")
        lines.append("")
        for file_path in checklist.files_to_reference:
            lines.append(f"- `{file_path}` - 查看相似模式和代码风格")
        lines.append("")
        return lines

    @staticmethod
    def _format_verification_reminders(
        checklist: PreImplementationChecklist,
    ) -> list[str]:
        """Format verification reminders section."""
        lines = []
        lines.append("### 验证提醒")
        lines.append("")
        for reminder in checklist.verification_reminders:
            lines.append(f"- [ ] {reminder}")
        lines.append("")
        return lines

    @staticmethod
    def _format_pre_start_checklist() -> list[str]:
        """格式化开始前检查清单部分。"""
        lines = []
        lines.append("### 开始实施前")
        lines.append("")
        lines.append("- [ ] 我已阅读并理解上述所有预测问题")
        lines.append(
            "- [ ] 我已查看参考文件以了解现有模式"
        )
        lines.append("- [ ] 我知道如何防止高概率问题")
        lines.append("- [ ] 我理解验证要求")
        lines.append("")
        return lines
