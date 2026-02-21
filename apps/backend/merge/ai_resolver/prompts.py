"""
Prompt Templates
================

Prompt templates for AI-based conflict resolution.

This module contains the prompt templates used to guide the AI
in merging conflicting code changes.
"""

from __future__ import annotations

# System prompt for the AI
SYSTEM_PROMPT = "你是一位专业的代码合并助手。保持简洁和精确。"

# Main merge prompt template
MERGE_PROMPT_TEMPLATE = """你是一位代码合并助手。你的任务是将来自多个开发任务的更改合并为一个一致的结果。

上下文：
{context}

指令：
1. 分析每个任务想要完成什么
2. 合并更改，保留所有任务意图
3. 通过理解语义目的来解决冲突
4. 只输出合并后的代码 - 不需要解释

规则：
- 所有任务的导入都应该被包含
- 所有钩子调用都应该被保留（顺序很重要：较早的任务在前）
- 如果多个任务修改了同一个函数，逻辑性地合并它们的更改
- 如果任务以不同方式包装 JSX，从外到内应用包装（较早的任务 = 外层）
- 保持代码风格一致

输出格式：
只返回合并后的代码块，用三个反引号和语言标识包裹：
```{language}
合并后的代码
```

现在合并代码："""

# Batch merge prompt template for multiple conflicts in the same file
BATCH_MERGE_PROMPT_TEMPLATE = """你是一位代码合并助手。你的任务是将来自多个开发任务的更改合并。

{file_path} 中有 {num_conflicts} 个冲突区域。解决每一个。

{combined_context}

对于每个冲突区域，在单独的代码块中输出合并后的代码，并标注位置：

## 位置：<location>
```{language}
合并后的代码
```

现在解决所有冲突："""


def format_merge_prompt(context: str, language: str) -> str:
    """
    Format the main merge prompt.

    Args:
        context: The conflict context to include
        language: Programming language for code block formatting

    Returns:
        Formatted prompt string
    """
    return MERGE_PROMPT_TEMPLATE.format(context=context, language=language)


def format_batch_merge_prompt(
    file_path: str,
    num_conflicts: int,
    combined_context: str,
    language: str,
) -> str:
    """
    Format the batch merge prompt for multiple conflicts.

    Args:
        file_path: Path to the file with conflicts
        num_conflicts: Number of conflicts to resolve
        combined_context: Combined context from all conflicts
        language: Programming language for code block formatting

    Returns:
        Formatted batch prompt string
    """
    return BATCH_MERGE_PROMPT_TEMPLATE.format(
        file_path=file_path,
        num_conflicts=num_conflicts,
        combined_context=combined_context,
        language=language,
    )
