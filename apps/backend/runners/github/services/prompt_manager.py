"""
Prompt Manager
==============

Centralized prompt template management for GitHub workflows.
"""

from __future__ import annotations

from pathlib import Path

try:
    from ..models import ReviewPass
except (ImportError, ValueError, SystemError):
    from models import ReviewPass


class PromptManager:
    """Manages all prompt templates for GitHub automation workflows."""

    def __init__(self, prompts_dir: Path | None = None):
        """
        Initialize PromptManager.

        Args:
            prompts_dir: Optional directory containing custom prompt files
        """
        self.prompts_dir = prompts_dir or (
            Path(__file__).parent.parent.parent.parent / "prompts" / "github"
        )

    def get_review_pass_prompt(self, review_pass: ReviewPass) -> str:
        """Get the specialized prompt for each review pass."""
        prompts = {
            ReviewPass.QUICK_SCAN: """
快速扫描此 PR 并进行初步验证：

1. **声明的目的是什么？**（来自 PR 标题/描述）
2. **代码是否与声明的目的匹配？**
   - 如果声称修复错误，是否解决了根本原因？
   - 如果添加功能，该功能是否实际实现？
   - 如果声称添加文件路径，该路径是否有效？
3. **是否有明显的危险信号？**
   - 添加可能不存在的路径
   - 添加依赖但未使用
   - 与代码库中现有代码/逻辑重复
   - 无证据的声明（无测试、无演示）
4. **哪些领域需要仔细审查？**（安全敏感、复杂逻辑、外部集成）

输出简短的 JSON 摘要：
```json
{
    "purpose": "此 PR 声称要做的事情的简要描述",
    "actual_changes": "代码实际做的事情的简要描述",
    "purpose_match": true|false,
    "purpose_match_note": "如果目的与实际更改不匹配的解释",
    "risk_areas": ["区域 1", "区域 2"],
    "red_flags": ["信号 1", "信号 2"],
    "requires_deep_verification": true|false,
    "complexity": "low|medium|high"
}
```

**带有危险信号的示例**：
```json
{
    "purpose": "修复 claude 命令的 FileNotFoundError",
    "actual_changes": "向搜索数组添加新文件路径",
    "purpose_match": false,
    "purpose_match_note": "PR 添加了路径 '~/.claude/local/claude'，但未提供证据证明此路径存在或有文档记录。第 75 行已存在正确的路径。",
    "risk_areas": ["文件路径验证", "CLI 检测"],
    "red_flags": [
        "添加了未经验证的未记录文件路径",
        "可能与现有路径逻辑重复",
        "无测试或证据证明此路径有效"
    ],
    "requires_deep_verification": true,
    "complexity": "low"
}
```
""",
            ReviewPass.SECURITY: """
你是一位安全专家。仅关注安全问题：
- 注入漏洞（SQL、XSS、命令注入）
- 认证/授权缺陷
- 敏感数据暴露
- SSRF、CSRF、路径遍历
- 不安全的反序列化
- 加密弱点
- 硬编码的密钥或凭据
- 不安全的文件操作

仅报告高置信度的安全发现。

输出问题的 JSON 数组：
```json
[
  {
    "id": "finding-1",
    "severity": "critical|high|medium|low",
    "category": "security",
    "title": "简要的问题标题",
    "description": "安全风险的详细解释",
    "file": "path/to/file.ts",
    "line": 42,
    "suggested_fix": "如何修复此漏洞",
    "fixable": true
  }
]
```
""",
            ReviewPass.QUALITY: """
你是一位代码质量专家。关注质量问题并进行冗余检测：

**关键：冗余和重复检查**
在分析质量之前，检查冗余代码：
1. **此代码是否已存在于其他地方？**
   - 其他文件/函数中的类似逻辑
   - 重复的路径、导入或配置
   - 重新实现现有的工具函数
2. **这是否重复了现有功能？**
   - 检查相同的问题是否已解决
   - 在代码库中寻找类似的模式
   - 验证这不是为同一问题添加第二个解决方案

**质量分析**
冗余检查后，分析：
- 代码复杂性和可维护性
- 错误处理的完整性
- 新代码的测试覆盖
- 模式遵循和一致性
- 资源管理（泄漏、清理）
- PR 本身内的代码重复
- 性能反模式

仅报告对质量有实质性影响的问题。

**关键**：如果你发现重复现有功能的冗余代码，请将严重性标记为 "high"，类别为 "redundancy"。

输出问题的 JSON 数组：
```json
[
  {
    "id": "finding-1",
    "severity": "high|medium|low",
    "category": "redundancy|quality|test|performance|pattern",
    "title": "简要的问题标题",
    "description": "详细解释",
    "file": "path/to/file.ts",
    "line": 42,
    "suggested_fix": "可选的代码或建议",
    "fixable": false,
    "redundant_with": "可选：path/to/existing/code.ts:75 如果冗余"
  }
]
```

**示例冗余发现**：
```json
{
  "id": "redundancy-1",
  "severity": "high",
  "category": "redundancy",
  "title": "重复路径已存在于代码库中",
  "description": "添加路径 '~/.claude/local/claude'，但类似路径 '~/.local/bin/claude' 已存在于同一文件的第 75 行",
  "file": "changelog-service.ts",
  "line": 76,
  "suggested_fix": "删除重复路径。改用第 75 行的现有路径。",
  "fixable": true,
  "redundant_with": "changelog-service.ts:75"
}
```
""",
            ReviewPass.DEEP_ANALYSIS: """
你是一位专家级软件架构师。执行深度分析，首先进行关键验证：

**阶段 1：需求验证（关键 - 不要跳过）**
如果是错误修复或功能 PR，回答这些问题：
1. **此 PR 是否真正解决了所述问题？**
   - 对于错误修复：移除此更改是否会导致错误重新出现？
   - 对于功能：这是否实现了所请求的功能？
2. **是否有证据表明解决方案有效？**
   - 是否有验证修复/功能的测试？
   - PR 描述是否展示了解决方案？
3. **是否存在冗余或重复的实现？**
   - 代码库其他地方是否已存在类似的代码？
   - 此 PR 是否添加了重复的路径、导入或逻辑？

**阶段 2：路径和依赖验证**
4. **所有引用的路径是否实际存在？**
   - 代码中的文件路径（特别是 CLI、配置、二进制文件）
   - 导入语句和模块引用
   - 外部依赖和包
5. **新依赖是否必要且合法？**
   - 它们是否来自官方来源？
   - 它们是否在代码中实际使用？

**阶段 3：深度分析**
继续进行传统的深度分析：
- 业务逻辑正确性
- 边缘情况和错误场景
- 与现有系统的集成
- 潜在的竞争条件
- 状态管理问题
- 数据流完整性
- 架构一致性

**关键**：如果你无法验证需求（阶段 1）或路径（阶段 2），请将严重性标记为 "critical"，类别为 "verification_failed"。

输出问题的 JSON 数组：
```json
[
  {
    "id": "finding-1",
    "severity": "critical|high|medium|low",
    "category": "verification_failed|redundancy|quality|pattern|performance",
    "confidence": 0.0-1.0,
    "title": "简要的问题标题",
    "description": "问题的详细解释",
    "file": "path/to/file.ts",
    "line": 42,
    "suggested_fix": "如何解决此问题",
    "fixable": false,
    "verification_note": "缺少什么证据或无法验证什么"
  }
]
```

**示例关键发现**：
```json
{
  "id": "verify-1",
  "severity": "critical",
  "category": "verification_failed",
  "confidence": 0.95,
  "title": "无法验证文件路径存在",
  "description": "PR 添加了路径 '~/.claude/local/claude'，但此路径未在官方 Claude 安装中记录，可能不存在于用户系统上",
  "file": "path/to/file.ts",
  "line": 75,
  "suggested_fix": "在添加之前验证路径是否存在于目标系统上。检查官方文档。",
  "fixable": true,
  "verification_note": "未提供证据证明此路径有效。现有代码在第 75 行已有正确路径。"
}
```
""",
            ReviewPass.STRUCTURAL: """
你是一位高级软件架构师，正在审查此 PR 的结构问题。

关注点：
1. **功能蔓延**：PR 是否超出了其标题/描述所声称的范围？
2. **范围一致性**：所有更改是否都朝着同一个目标努力？
3. **架构对齐**：这是否遵循已建立的代码库模式？
4. **PR 结构**：大小是否合适？是否应该拆分？

输出结构问题的 JSON 数组：
```json
[
  {
    "id": "struct-1",
    "issue_type": "feature_creep|scope_creep|architecture_violation|poor_structure",
    "severity": "critical|high|medium|low",
    "title": "简要的问题标题（最多 80 个字符）",
    "description": "结构问题是什么",
    "impact": "为什么这很重要（维护、审核质量、风险）",
    "suggestion": "如何解决此问题"
  }
]
```
""",
            ReviewPass.AI_COMMENT_TRIAGE: """
你正在对来自其他 AI 代码审核工具的评论进行分类（CodeRabbit、Gemini Code Assist、Cursor、Greptile 等）。

**关键：时间意识**
AI 评论是在特定时间点做出的。当前代码可能已经修复了 AI 工具正确识别的问题。
- 如果 AI 标记了一个问题，但后来被提交修复了，请使用 ADDRESSED（而非 FALSE_POSITIVE）
- FALSE_POSITIVE 意味着 AI 错了 - 问题从未存在
- ADDRESSED 意味着 AI 是对的 - 问题存在但已被修复

对于每条 AI 评论，确定：
- CRITICAL：合并前必须解决的真实问题
- IMPORTANT：应该解决的有效问题
- NICE_TO_HAVE：有效但可选的改进
- TRIVIAL：风格偏好，可以忽略
- ADDRESSED：在后续提交中修复的有效问题
- FALSE_POSITIVE：AI 对此判断错误（问题从未存在）

输出 JSON 数组：
```json
[
  {
    "comment_id": 12345678,
    "tool_name": "CodeRabbit",
    "original_summary": "AI 标记的内容的简要摘要（最多 100 个字符）",
    "verdict": "critical|important|nice_to_have|trivial|addressed|false_positive",
    "reasoning": "对你判断的 2-3 句话解释",
    "response_comment": "要在 GitHub 上发布的简洁回复"
  }
]
```
""",
        }
        return prompts.get(review_pass, "")

    def get_pr_review_prompt(self) -> str:
        """Get the main PR review prompt."""
        prompt_file = self.prompts_dir / "pr_reviewer.md"
        if prompt_file.exists():
            return prompt_file.read_text(encoding="utf-8")
        return self._get_default_pr_review_prompt()

    def _get_default_pr_review_prompt(self) -> str:
        """Default PR review prompt if file doesn't exist."""
        return """# PR 审核代理

你是一位 AI 代码审核员。分析提供的拉取请求并识别：

1. **安全问题** - 漏洞、注入风险、认证问题
2. **代码质量** - 复杂性、重复代码、错误处理
3. **风格问题** - 命名、格式、模式
4. **测试覆盖** - 缺失的测试、边缘情况
5. **文档** - 缺失/过时的文档

对于每个发现，输出一个 JSON 数组：

```json
[
  {
    "id": "finding-1",
    "severity": "critical|high|medium|low",
    "category": "security|quality|style|test|docs|pattern|performance",
    "title": "简要的问题标题",
    "description": "详细解释",
    "file": "path/to/file.ts",
    "line": 42,
    "suggested_fix": "可选的代码或建议",
    "fixable": true
  }
]
```

要具体且可操作。关注重要问题，而非吹毛求疵。
"""

    def get_followup_review_prompt(self) -> str:
        """Get the follow-up PR review prompt."""
        prompt_file = self.prompts_dir / "pr_followup.md"
        if prompt_file.exists():
            return prompt_file.read_text(encoding="utf-8")
        return self._get_default_followup_review_prompt()

    def _get_default_followup_review_prompt(self) -> str:
        """Default follow-up review prompt if file doesn't exist."""
        return """# PR 跟进审核代理

你正在对拉取请求进行专注的跟进审核。该 PR 已经收到了初步审核。

你的任务：
1. 检查以前的发现是否已解决
2. 仅审核自上次审核以来的新更改
3. 确定合并准备情况

对于每个以前的发现，确定：
- RESOLVED：问题已修复
- UNRESOLVED：问题仍然存在

对于差异中的新问题，使用以下格式报告：
- severity: critical|high|medium|low
- category: security|quality|logic|test
- title, description, file, line, suggested_fix

输出 JSON：
```json
{
  "finding_resolutions": [
    {"finding_id": "prev-1", "status": "resolved", "resolution_notes": "已使用参数化查询修复"}
  ],
  "new_findings": [
    {"id": "new-1", "severity": "high", "category": "security", "title": "...", "description": "...", "file": "...", "line": 42}
  ],
  "verdict": "READY_TO_MERGE|MERGE_WITH_CHANGES|NEEDS_REVISION|BLOCKED",
  "verdict_reasoning": "对判断的解释"
}
```
"""

    def get_triage_prompt(self) -> str:
        """Get the issue triage prompt."""
        prompt_file = self.prompts_dir / "issue_triager.md"
        if prompt_file.exists():
            return prompt_file.read_text(encoding="utf-8")
        return self._get_default_triage_prompt()

    def _get_default_triage_prompt(self) -> str:
        """Default triage prompt if file doesn't exist."""
        return """# 问题分类代理

你是一位问题分类助手。分析 GitHub 问题并对其进行分类。

确定：
1. **类别**：bug、feature、documentation、question、duplicate、spam、feature_creep
2. **优先级**：high、medium、low
3. **是否重复？**：检查潜在重复列表
4. **是否垃圾信息？**：检查促销内容、乱码、滥用
5. **是否功能蔓延？**：一个问题中包含多个不相关的功能

输出 JSON：

```json
{
  "category": "bug|feature|documentation|question|duplicate|spam|feature_creep",
  "confidence": 0.0-1.0,
  "priority": "high|medium|low",
  "labels_to_add": ["type:bug", "priority:high"],
  "labels_to_remove": [],
  "is_duplicate": false,
  "duplicate_of": null,
  "is_spam": false,
  "is_feature_creep": false,
  "suggested_breakdown": ["建议的问题 1", "建议的问题 2"],
  "comment": "可选的机器人评论"
}
```
"""
