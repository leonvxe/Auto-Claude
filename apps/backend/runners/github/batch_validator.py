"""
Batch Validation Agent
======================

AI layer that validates issue batching using Claude SDK with extended thinking.
Reviews whether semantically grouped issues actually belong together.
"""

from __future__ import annotations

import importlib.util
import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# Check for Claude SDK availability without importing (avoids unused import warning)
CLAUDE_SDK_AVAILABLE = importlib.util.find_spec("claude_agent_sdk") is not None

# Default model and thinking configuration
# Note: Default uses shorthand "sonnet" which gets resolved via resolve_model_id()
# to respect environment variable overrides (e.g., ANTHROPIC_DEFAULT_SONNET_MODEL)
DEFAULT_MODEL = "sonnet"
DEFAULT_THINKING_BUDGET = 10000  # Medium thinking


@dataclass
class BatchValidationResult:
    """Result of batch validation."""

    batch_id: str
    is_valid: bool
    confidence: float  # 0.0 - 1.0
    reasoning: str
    suggested_splits: list[list[int]] | None  # If invalid, suggest how to split
    common_theme: str  # Refined theme description

    def to_dict(self) -> dict[str, Any]:
        return {
            "batch_id": self.batch_id,
            "is_valid": self.is_valid,
            "confidence": self.confidence,
            "reasoning": self.reasoning,
            "suggested_splits": self.suggested_splits,
            "common_theme": self.common_theme,
        }


VALIDATION_PROMPT = """你正在审查一批通过语义相似性分组的 GitHub 问题。
你的工作是验证这些问题是否真正属于一起，可以进行单一的合并修复/PR。

问题应该仅在以下情况下一起批处理：
1. 它们描述相同的根本原因或密切相关的症状
2. 它们可以在一个拉取请求中一起修复
3. 修复一个自然会解决其他问题
4. 它们影响代码库的同一组件/区域

问题不应该一起批处理，如果：
1. 它们只是主题相似但有不同的根本原因
2. 它们需要单独的、不相关的修复
3. 一个是功能请求，另一个是错误修复
4. 它们影响代码库完全不同的部分

## 要验证的批次

批次 ID：{batch_id}
主要问题：#{primary_issue}
检测到的主题：{themes}

### 此批次中的问题：

{issues_formatted}

## 你的任务

分析这些问题是否真正属于一起。考虑：
- 它们是否共享一个共同的根本原因？
- 单个 PR 是否可以合理地修复所有这些问题？
- 是否有任何不合适的异常值？

以 JSON 对象响应：
```json
{{
  "is_valid": true/false,
  "confidence": 0.0-1.0,
  "reasoning": "对你决定的简要解释",
  "suggested_splits": null or [[issue_numbers], [issue_numbers]] if invalid,
  "common_theme": "对有效问题联系的精炼描述"
}}
```

仅输出 JSON，不要其他文本。"""


class BatchValidator:
    """
    Validates issue batches using Claude SDK with extended thinking.

    Usage:
        validator = BatchValidator(project_dir=Path("."))
        result = await validator.validate_batch(batch)

        if not result.is_valid:
            # Split the batch according to suggestions
            new_batches = result.suggested_splits
    """

    def __init__(
        self,
        project_dir: Path | None = None,
        model: str = DEFAULT_MODEL,
        thinking_budget: int = DEFAULT_THINKING_BUDGET,
    ):
        # Resolve model shorthand via environment variable override if configured
        self.model = self._resolve_model(model)
        self.thinking_budget = thinking_budget
        self.project_dir = project_dir or Path.cwd()

        if not CLAUDE_SDK_AVAILABLE:
            logger.warning(
                "claude-agent-sdk not available. Batch validation will be skipped."
            )

    def _resolve_model(self, model: str) -> str:
        """Resolve model shorthand via phase_config.resolve_model_id()."""
        try:
            # Use the established try/except pattern for imports (matching
            # parallel_orchestrator_reviewer.py and other files in runners/github/services/)
            # This ensures consistency across the codebase and proper caching in sys.modules.
            from ..phase_config import resolve_model_id

            return resolve_model_id(model)
        except (ImportError, ValueError, SystemError):
            # Fallback to absolute import - wrap in try/except for safety
            try:
                from phase_config import resolve_model_id

                return resolve_model_id(model)
            except Exception as e:
                # Log and return original model as final fallback
                logger.debug(
                    f"Fallback import failed, using original model '{model}': {e}"
                )
                return model
        except Exception as e:
            # Log at debug level to aid diagnosis without polluting normal output
            logger.debug(
                f"Model resolution via phase_config failed, using original model '{model}': {e}"
            )
            # Fallback to returning the original model string
            return model

    def _format_issues(self, issues: list[dict[str, Any]]) -> str:
        """格式化问题用于提示词。"""
        formatted = []
        for issue in issues:
            labels = ", ".join(issue.get("labels", [])) or "无"
            body = issue.get("body", "")[:500]  # 截断长内容
            if len(issue.get("body", "")) > 500:
                body += "..."

            formatted.append(f"""
**问题 #{issue["issue_number"]}**：{issue["title"]}
- 标签：{labels}
- 与主要问题的相似度：{issue.get("similarity_to_primary", 1.0):.0%}
- 内容：{body}
""")
        return "\n---\n".join(formatted)

    async def validate_batch(
        self,
        batch_id: str,
        primary_issue: int,
        issues: list[dict[str, Any]],
        themes: list[str],
    ) -> BatchValidationResult:
        """
        Validate a batch of issues.

        Args:
            batch_id: Unique batch identifier
            primary_issue: The primary/anchor issue number
            issues: List of issue dicts with issue_number, title, body, labels, similarity_to_primary
            themes: Detected common themes

        Returns:
            BatchValidationResult with validation decision
        """
        # Single issue batches are always valid
        if len(issues) <= 1:
            return BatchValidationResult(
                batch_id=batch_id,
                is_valid=True,
                confidence=1.0,
                reasoning="Single issue batch - no validation needed",
                suggested_splits=None,
                common_theme=themes[0] if themes else "single issue",
            )

        # Check if SDK is available
        if not CLAUDE_SDK_AVAILABLE:
            logger.warning("Claude SDK not available, assuming batch is valid")
            return BatchValidationResult(
                batch_id=batch_id,
                is_valid=True,
                confidence=0.5,
                reasoning="Validation skipped - Claude SDK not available",
                suggested_splits=None,
                common_theme=themes[0] if themes else "",
            )

        # Format the prompt
        prompt = VALIDATION_PROMPT.format(
            batch_id=batch_id,
            primary_issue=primary_issue,
            themes=", ".join(themes) if themes else "none detected",
            issues_formatted=self._format_issues(issues),
        )

        try:
            # Create settings for minimal permissions (no tools needed)
            settings = {
                "permissions": {
                    "defaultMode": "ignore",
                    "allow": [],
                },
            }

            settings_file = self.project_dir / ".batch_validator_settings.json"
            with open(settings_file, "w", encoding="utf-8") as f:
                json.dump(settings, f)

            try:
                # Create Claude SDK client with extended thinking
                from core.simple_client import create_simple_client

                client = create_simple_client(
                    agent_type="batch_validation",
                    model=self.model,
                    system_prompt="你是一位 GitHub 问题分析专家，擅长判断是否应该将问题组合在一起进行统一修复。",
                    cwd=self.project_dir,
                    max_thinking_tokens=self.thinking_budget,  # Extended thinking
                )

                async with client:
                    await client.query(prompt)
                    result_text = await self._collect_response(client)

                # Parse JSON response
                result_json = self._parse_json_response(result_text)

                return BatchValidationResult(
                    batch_id=batch_id,
                    is_valid=result_json.get("is_valid", True),
                    confidence=result_json.get("confidence", 0.5),
                    reasoning=result_json.get("reasoning", "No reasoning provided"),
                    suggested_splits=result_json.get("suggested_splits"),
                    common_theme=result_json.get("common_theme", ""),
                )

            finally:
                # Cleanup settings file
                if settings_file.exists():
                    settings_file.unlink()

        except Exception as e:
            logger.error(f"Batch validation failed: {e}")
            # On error, assume valid to not block the flow
            return BatchValidationResult(
                batch_id=batch_id,
                is_valid=True,
                confidence=0.5,
                reasoning=f"Validation error (assuming valid): {str(e)}",
                suggested_splits=None,
                common_theme=themes[0] if themes else "",
            )

    async def _collect_response(self, client: Any) -> str:
        """Collect text response from Claude client."""
        response_text = ""

        async for msg in client.receive_response():
            msg_type = type(msg).__name__

            if msg_type == "AssistantMessage":
                for content in msg.content:
                    if hasattr(content, "text"):
                        response_text += content.text

        return response_text

    def _parse_json_response(self, text: str) -> dict[str, Any]:
        """Parse JSON from the response, handling markdown code blocks."""
        # Try to extract JSON from markdown code block
        if "```json" in text:
            start = text.find("```json") + 7
            end = text.find("```", start)
            if end > start:
                text = text[start:end].strip()
        elif "```" in text:
            start = text.find("```") + 3
            end = text.find("```", start)
            if end > start:
                text = text[start:end].strip()

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # Try to find JSON object in text
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(text[start:end])
            raise


async def validate_batches(
    batches: list[dict[str, Any]],
    project_dir: Path | None = None,
    model: str = DEFAULT_MODEL,
    thinking_budget: int = DEFAULT_THINKING_BUDGET,
) -> list[BatchValidationResult]:
    """
    Validate multiple batches.

    Args:
        batches: List of batch dicts with batch_id, primary_issue, issues, common_themes
        project_dir: Project directory for Claude SDK
        model: Model to use for validation
        thinking_budget: Token budget for extended thinking

    Returns:
        List of BatchValidationResult
    """
    validator = BatchValidator(
        project_dir=project_dir,
        model=model,
        thinking_budget=thinking_budget,
    )
    results = []

    for batch in batches:
        result = await validator.validate_batch(
            batch_id=batch["batch_id"],
            primary_issue=batch["primary_issue"],
            issues=batch["issues"],
            themes=batch.get("common_themes", []),
        )
        results.append(result)
        logger.info(
            f"Batch {batch['batch_id']}: valid={result.is_valid}, "
            f"confidence={result.confidence:.0%}, theme='{result.common_theme}'"
        )

    return results
