#!/usr/bin/env python3
"""
Self-Critique System
====================

Implements a self-critique loop that agents must run before marking subtasks complete.
This helps catch quality issues early, before verification stage.

The critique system ensures:
- Code follows patterns from reference files
- All required files were modified/created
- Error handling is present
- No debugging artifacts left behind
- Implementation matches subtask requirements
"""

import re
from dataclasses import dataclass, field


@dataclass
class CritiqueResult:
    """Result of a self-critique evaluation."""

    passes: bool
    issues: list[str] = field(default_factory=list)
    improvements_made: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to dictionary for storage."""
        return {
            "passes": self.passes,
            "issues": self.issues,
            "improvements_made": self.improvements_made,
            "recommendations": self.recommendations,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CritiqueResult":
        """Load from dictionary."""
        return cls(
            passes=data.get("passes", False),
            issues=data.get("issues", []),
            improvements_made=data.get("improvements_made", []),
            recommendations=data.get("recommendations", []),
        )


def generate_critique_prompt(
    subtask: dict, files_modified: list[str], patterns_from: list[str]
) -> str:
    """
    Generate a critique prompt for the agent to self-evaluate.

    Args:
        subtask: The subtask being implemented
        files_modified: List of files actually modified
        patterns_from: List of pattern files to compare against

    Returns:
        Formatted prompt for self-critique
    """
    subtask_id = subtask.get("id", "unknown")
    subtask_desc = subtask.get("description", "No description")
    service = subtask.get("service", "all services")
    files_to_modify = subtask.get("files_to_modify", [])
    files_to_create = subtask.get("files_to_create", [])

    prompt = f"""## 强制自我审查: {subtask_id}

**子任务描述:** {subtask_desc}
**服务:** {service}

在将此子任务标记为完成之前，你必须执行彻底的自我审查。
这不是可选项 - 这是一个必须的质量关卡。

### 第一步: 代码质量检查清单

根据以下标准审查你的实现:

**模式遵循:**
- [ ] 严格遵循参考文件的模式: {", ".join(patterns_from) if patterns_from else "无"}
- [ ] 变量命名符合代码库规范
- [ ] 导入组织正确（分组、排序）
- [ ] 代码风格与现有文件一致

**错误处理:**
- [ ] 在可能失败的操作中有 try-catch 块
- [ ] 有意义的错误消息
- [ ] 正确的错误传播
- [ ] 考虑了边界情况

**代码整洁度:**
- [ ] 没有用于调试的 console.log/print 语句
- [ ] 没有注释掉的代码块
- [ ] 没有无上下文的 TODO 注释
- [ ] 没有应该可配置的硬编码值

**最佳实践:**
- [ ] 函数专注且单一目的
- [ ] 没有代码重复
- [ ] 适当使用常量
- [ ] 在需要的地方有文档/注释

### 第二步: 实现完整性

**修改的文件:**
预期: {", ".join(files_to_modify) if files_to_modify else "无"}
实际: {", ".join(files_modified) if files_modified else "无"}
- [ ] 所有 files_to_modify 实际上都被修改了
- [ ] 没有修改意外文件

**创建的文件:**
预期: {", ".join(files_to_create) if files_to_create else "无"}
- [ ] 所有 files_to_create 实际上都被创建了
- [ ] 文件遵循命名规范

**要求:**
- [ ] 子任务描述要求完全满足
- [ ] 考虑了 spec 中的所有验收标准
- [ ] 没有范围蔓延 - 保持在子任务边界内

### 第三步: 潜在问题分析

列出你的实现中的任何问题、限制或潜在问题:

1. [问题 1，或"未识别到问题"]
2. [问题 2，如果有]
3. [问题 3，如果有]

要诚实。现在发现问题比在验证期间发现要好。

### 第四步: 所做的改进

如果你在审查中发现了问题，列出你修复的内容:

1. [改进 1，或"无需修复"]
2. [改进 2，如果适用]
3. [改进 3，如果适用]

### 第五步: 最终裁决

**是否继续:** [是/否 - 只有所有关键项目都通过时才能选择是]

**原因:** [你决策的简要说明]

**信心:** [高/中/低 - 你对这个实现有多大信心?]

---

## 代理指令

1. 逐个系统地完成每个部分
2. 诚实地检查每个框 - 不要跳过项目
3. 如果发现问题，在继续之前修复它们
4. 修复后重新运行此审查
5. 只有当裁决为是且信心为高时，才将子任务标记为完成
6. 在你的响应中记录审查结果

记住: 下一个会话没有上下文。你现在遗漏的质量问题以后将更难修复。
"""

    return prompt


def parse_critique_response(response: str) -> CritiqueResult:
    """
    Parse the agent's critique response into structured data.

    Args:
        response: The agent's response to the critique prompt

    Returns:
        CritiqueResult with parsed information
    """
    issues = []
    improvements = []
    recommendations = []
    passes = False

    # Extract PROCEED verdict (支持中英文)
    proceed_match = re.search(
        r"\*\*(?:PROCEED|是否继续):\*\*\s*\[?\s*(YES|NO|是|否)", response, re.IGNORECASE
    )
    if proceed_match:
        verdict = proceed_match.group(1).upper()
        passes = verdict in ("YES", "是")

    # Extract issues from Step 3 (支持中英文标题)
    issues_section = re.search(
        r"### (?:STEP 3:.*?Potential Issues|第三步:.*?潜在问题).*?\n\n(.*?)(?=###|\Z)",
        response,
        re.DOTALL | re.IGNORECASE,
    )
    if issues_section:
        issue_lines = issues_section.group(1).strip().split("\n")
        for line in issue_lines:
            line = line.strip()
            if not line or line.startswith("---"):
                continue
            # Remove list markers
            issue = re.sub(r"^\d+\.\s*|\*\s*|-\s*", "", line).strip()
            # Skip if it's a placeholder or indicates no issues
            if (
                issue
                and issue.lower()
                not in ["none", "none identified", "no issues", "no concerns",
                        "无", "未识别到问题", "没有问题", "无问题"]
                and issue
                not in [
                    '[Issue 1, or "None identified"]',
                    "[Issue 2, if any]",
                    "[Issue 3, if any]",
                    '[问题 1，或"未识别到问题"]',
                    "[问题 2，如果有]",
                    "[问题 3，如果有]",
                ]
            ):
                issues.append(issue)

    # Extract improvements from Step 4 (支持中英文标题)
    improvements_section = re.search(
        r"### (?:STEP 4:.*?Improvements Made|第四步:.*?所做的改进).*?\n\n(.*?)(?=###|\Z)",
        response,
        re.DOTALL | re.IGNORECASE,
    )
    if improvements_section:
        improvement_lines = improvements_section.group(1).strip().split("\n")
        for line in improvement_lines:
            line = line.strip()
            if not line or line.startswith("---"):
                continue
            # Remove list markers
            improvement = re.sub(r"^\d+\.\s*|\*\s*|-\s*", "", line).strip()
            # Skip if it's a placeholder or indicates no improvements
            if (
                improvement
                and improvement.lower()
                not in ["none", "no fixes needed", "no improvements", "n/a",
                        "无", "无需修复", "没有改进"]
                and improvement
                not in [
                    '[Improvement 1, or "No fixes needed"]',
                    "[Improvement 2, if applicable]",
                    "[Improvement 3, if applicable]",
                    '[改进 1，或"无需修复"]',
                    "[改进 2，如果适用]",
                    "[改进 3，如果适用]",
                ]
            ):
                improvements.append(improvement)

    # Extract confidence level as recommendation (支持中英文)
    confidence_match = re.search(
        r"\*\*(?:CONFIDENCE|信心):\*\*\s*\[?\s*(High|Medium|Low|高|中|低)", response, re.IGNORECASE
    )
    if confidence_match:
        confidence = confidence_match.group(1).lower()
        confidence_cn = {"high": "高", "medium": "中", "low": "低", "高": "高", "中": "中", "低": "低"}
        if confidence not in ("high", "高"):
            recommendations.append(
                f"信心水平: {confidence_cn.get(confidence, confidence)} - 建议额外审查"
            )

    return CritiqueResult(
        passes=passes,
        issues=issues,
        improvements_made=improvements,
        recommendations=recommendations,
    )


def should_proceed(result: CritiqueResult) -> bool:
    """
    Determine if the subtask should be marked complete based on critique.

    Args:
        result: The critique result

    Returns:
        True if subtask can be marked complete, False otherwise
    """
    # Must pass the critique
    if not result.passes:
        return False

    # If there are unresolved issues, don't proceed
    if result.issues:
        return False

    return True


def format_critique_summary(result: CritiqueResult) -> str:
    """
    Format a critique result as a human-readable summary.

    Args:
        result: The critique result

    Returns:
        Formatted summary string
    """
    lines = ["## Critique Summary"]
    lines.append("")
    lines.append(f"**Status:** {'PASSED ✓' if result.passes else 'FAILED ✗'}")
    lines.append("")

    if result.issues:
        lines.append("**Issues Identified:**")
        for i, issue in enumerate(result.issues, 1):
            lines.append(f"{i}. {issue}")
        lines.append("")

    if result.improvements_made:
        lines.append("**Improvements Made:**")
        for i, improvement in enumerate(result.improvements_made, 1):
            lines.append(f"{i}. {improvement}")
        lines.append("")

    if result.recommendations:
        lines.append("**Recommendations:**")
        for i, rec in enumerate(result.recommendations, 1):
            lines.append(f"{i}. {rec}")
        lines.append("")

    if should_proceed(result):
        lines.append("**Decision:** Subtask is ready to be marked complete.")
    else:
        lines.append("**Decision:** Subtask needs more work before completion.")

    return "\n".join(lines)


# Example usage for testing
if __name__ == "__main__":
    # Demo subtask
    subtask = {
        "id": "auth-middleware",
        "description": "Add JWT authentication middleware",
        "service": "backend",
        "files_to_modify": ["app/middleware/auth.py"],
        "patterns_from": ["app/middleware/cors.py"],
    }

    files_modified = ["app/middleware/auth.py"]

    # Generate prompt
    prompt = generate_critique_prompt(subtask, files_modified, subtask["patterns_from"])
    print(prompt)
    print("\n" + "=" * 80 + "\n")

    # Simulate a critique response
    sample_response = """
### STEP 3: Potential Issues Analysis

1. Token expiration edge case not fully tested
2. None

### STEP 4: Improvements Made

1. Added comprehensive error handling for invalid tokens
2. Improved logging for debugging
3. Added input validation for JWT format

### STEP 5: Final Verdict

**PROCEED:** YES

**REASON:** All critical items verified, patterns followed, error handling complete

**CONFIDENCE:** High
"""

    # Parse response
    result = parse_critique_response(sample_response)
    print(format_critique_summary(result))
    print(f"\nShould proceed: {should_proceed(result)}")
