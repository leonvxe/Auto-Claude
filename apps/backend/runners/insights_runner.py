#!/usr/bin/env python3
"""
Insights Runner - AI chat for codebase insights using Claude SDK

This script provides an AI-powered chat interface for asking questions
about a codebase. It can also suggest tasks based on the conversation.
"""

import argparse
import asyncio
import base64
import json
import sys
import tempfile
from pathlib import Path

# Add auto-claude to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Validate platform-specific dependencies BEFORE any imports that might
# trigger graphiti_core -> real_ladybug -> pywintypes import chain (ACS-253)
from core.dependency_validator import validate_platform_dependencies

validate_platform_dependencies()

# Load .env file with centralized error handling
from cli.utils import import_dotenv

load_dotenv = import_dotenv()

env_file = Path(__file__).parent.parent / ".env"
if env_file.exists():
    load_dotenv(env_file)

try:
    from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient

    SDK_AVAILABLE = True
except ImportError:
    SDK_AVAILABLE = False
    ClaudeAgentOptions = None
    ClaudeSDKClient = None

from core.auth import ensure_claude_code_oauth_token, get_auth_token
from debug import (
    debug,
    debug_detailed,
    debug_error,
    debug_section,
    debug_success,
)
from phase_config import get_thinking_budget, resolve_model_id, sanitize_thinking_level


def load_project_context(project_dir: str) -> str:
    """Load project context for the AI."""
    context_parts = []

    # Load project index if available (from .auto-claude - the installed instance)
    index_path = Path(project_dir) / ".auto-claude" / "project_index.json"
    if index_path.exists():
        try:
            with open(index_path, encoding="utf-8") as f:
                index = json.load(f)
            # Summarize the index for context
            summary = {
                "project_root": index.get("project_root", ""),
                "project_type": index.get("project_type", "unknown"),
                "services": list(index.get("services", {}).keys()),
                "infrastructure": index.get("infrastructure", {}),
            }
            context_parts.append(
                f"## 项目结构\n```json\n{json.dumps(summary, indent=2)}\n```"
            )
        except Exception:
            pass

    # Load roadmap if available
    roadmap_path = Path(project_dir) / ".auto-claude" / "roadmap" / "roadmap.json"
    if roadmap_path.exists():
        try:
            with open(roadmap_path, encoding="utf-8") as f:
                roadmap = json.load(f)
            # Summarize roadmap
            features = roadmap.get("features", [])
            feature_summary = [
                {"title": f.get("title", ""), "status": f.get("status", "")}
                for f in features[:10]
            ]
            context_parts.append(
                f"## 路线图功能\n```json\n{json.dumps(feature_summary, indent=2)}\n```"
            )
        except Exception:
            pass

    # Load existing tasks
    tasks_path = Path(project_dir) / ".auto-claude" / "specs"
    if tasks_path.exists():
        try:
            task_dirs = [d for d in tasks_path.iterdir() if d.is_dir()]
            task_names = [d.name for d in task_dirs[:10]]
            if task_names:
                context_parts.append(
                    "## 现有任务/规格\n- " + "\n- ".join(task_names)
                )
        except Exception:
            pass

    return (
        "\n\n".join(context_parts)
        if context_parts
        else "尚无项目上下文可用。"
    )


ALLOWED_MIME_TYPES = frozenset(
    ["image/png", "image/jpeg", "image/jpg", "image/gif", "image/webp"]
)

MAX_IMAGE_FILE_SIZE = 10 * 1024 * 1024  # 10 MB (aligned with frontend MAX_IMAGE_SIZE)


def load_images_from_manifest(manifest_path: str) -> list[dict]:
    """Load images from a manifest JSON file.

    The manifest contains an array of objects with 'path' and 'mimeType' fields.
    Each image file is read as binary and encoded to base64.

    Returns a list of dicts with 'media_type' and 'data' (base64-encoded) fields.
    """
    images = []
    tmp_dir = Path(tempfile.gettempdir()).resolve()

    try:
        with open(manifest_path, encoding="utf-8") as f:
            manifest = json.load(f)

        for entry in manifest:
            image_path = entry.get("path")
            mime_type = entry.get("mimeType", "image/png")

            if not image_path:
                debug_error(
                    "insights_runner",
                    "图片条目缺少 path 字段",
                )
                continue

            # Validate path is within temp directory before checking existence
            try:
                resolved = Path(image_path).resolve()
                if not resolved.is_relative_to(tmp_dir):
                    debug_error(
                        "insights_runner",
                        f"图片路径在临时目录之外，跳过：{image_path}",
                    )
                    continue
            except (ValueError, OSError):
                debug_error(
                    "insights_runner",
                    f"无效的图片路径，跳过：{image_path}",
                )
                continue

            if not resolved.exists():
                debug_error(
                    "insights_runner",
                    f"图片文件未找到：{image_path}",
                )
                continue

            # 根据 allowlist 验证 MIME 类型
            if mime_type not in ALLOWED_MIME_TYPES:
                debug_error(
                    "insights_runner",
                    f"无效的 MIME 类型 '{mime_type}'，跳过：{image_path}",
                )
                continue

            # Validate file size
            file_size = resolved.stat().st_size
            if file_size > MAX_IMAGE_FILE_SIZE:
                debug_error(
                    "insights_runner",
                    f"图片过大（{file_size} 字节），跳过：{image_path}",
                )
                continue

            try:
                with open(resolved, "rb") as img_f:
                    image_data = base64.b64encode(img_f.read()).decode("utf-8")
                images.append(
                    {
                        "media_type": mime_type,
                        "data": image_data,
                    }
                )
                debug(
                    "insights_runner",
                    "已加载图片",
                    path=image_path,
                    mime_type=mime_type,
                    size_bytes=file_size,
                )
            except Exception as e:
                debug_error(
                    "insights_runner",
                    f"读取图片失败 {image_path}：{e}",
                )

    except (json.JSONDecodeError, OSError) as e:
        debug_error("insights_runner", f"加载图片清单失败：{e}")

    return images


def build_system_prompt(project_dir: str) -> str:
    """Build the system prompt for the insights agent."""
    context = load_project_context(project_dir)

    return f"""你是一位 AI 助手，帮助开发者理解和处理他们的代码库。
你可以访问以下项目上下文：

{context}

你的能力：
1. 回答关于代码库结构、模式和架构的问题
2. 基于代码建议改进、功能或错误修复
3. 帮助规划新功能的实施
4. 提供代码示例和解释

当用户要求创建任务、希望将对话转为任务，或你认为创建任务会有帮助时，请以以下格式在单行上输出任务建议：
__TASK_SUGGESTION__:{{"title": "任务标题", "description": "任务涉及内容的详细描述", "metadata": {{"category": "feature", "complexity": "medium", "impact": "medium"}}}}

有效类别：feature、bug_fix、refactoring、documentation、security、performance、ui_ux、infrastructure、testing
有效复杂度：trivial、small、medium、large、complex
有效影响：low、medium、high、critical

保持对话和帮助的态度。专注于提供可操作的洞察和清晰的解释。
保持回复简洁但信息丰富。"""


async def run_with_sdk(
    project_dir: str,
    message: str,
    history: list,
    model: str = "sonnet",  # Shorthand - resolved via API Profile if configured
    thinking_level: str = "medium",
    images: list[dict] | None = None,
) -> None:
    """使用 Claude SDK 通过流式传输运行聊天。"""
    if not SDK_AVAILABLE:
        print("Claude SDK 不可用，回退到简单模式", file=sys.stderr)
        run_simple(project_dir, message, history, images)
        return

    if not get_auth_token():
        print(
            "未找到身份验证令牌，回退到简单模式",
            file=sys.stderr,
        )
        run_simple(project_dir, message, history, images)
        return

    # Ensure SDK can find the token
    ensure_claude_code_oauth_token()

    system_prompt = build_system_prompt(project_dir)
    project_path = Path(project_dir).resolve()

    # Build conversation context from history
    conversation_context = ""
    for msg in history[:-1]:  # Exclude the latest message
        role = "User" if msg.get("role") == "user" else "Assistant"
        conversation_context += f"\n{role}: {msg['content']}\n"

    # 使用对话历史构建完整提示词
    full_prompt = message
    if conversation_context.strip():
        full_prompt = f"""之前的对话：
{conversation_context}

当前问题：{message}"""

    # Convert thinking level to token budget
    max_thinking_tokens = get_thinking_budget(thinking_level)

    debug(
        "insights_runner",
        "使用模型配置",
        model=model,
        thinking_level=thinking_level,
        max_thinking_tokens=max_thinking_tokens,
    )

    try:
        options_kwargs = {
            "model": resolve_model_id(model),  # Resolve via API Profile if configured
            "system_prompt": system_prompt,
            "allowed_tools": ["Read", "Glob", "Grep"],
            "max_turns": 30,  # Allow sufficient turns for codebase exploration
            "cwd": str(project_path),
        }

        options_kwargs["max_thinking_tokens"] = max_thinking_tokens

        # Create Claude SDK client with appropriate settings for insights
        client = ClaudeSDKClient(options=ClaudeAgentOptions(**options_kwargs))

        # Use async context manager pattern
        async with client:
            # Build the query - images are stored for reference but SDK doesn't support multi-modal input yet
            if images:
                debug(
                    "insights_runner",
                    "已附加图片但 SDK 不支持多模态输入",
                    image_count=len(images),
                )

                # TODO: 当 SDK 支持多模态内容块时，更新此处。
                image_note = f"\n\n[注意：用户附加了 {len(images)} 张图片，但当前 SDK 版本不支持多模态输入。请要求用户描述图片内容。]"
                print(
                    "警告：图片附件无法在 SDK 模式下发送给模型。正在发送仅文本查询。",
                    file=sys.stderr,
                )
                await client.query(full_prompt + image_note)
            else:
                # Send the query as plain text
                await client.query(full_prompt)

            # Stream the response
            response_text = ""
            current_tool = None

            async for msg in client.receive_response():
                msg_type = type(msg).__name__
                debug_detailed("insights_runner", "收到消息", msg_type=msg_type)

                if msg_type == "AssistantMessage" and hasattr(msg, "content"):
                    for block in msg.content:
                        block_type = type(block).__name__
                        debug_detailed(
                            "insights_runner", "处理块", block_type=block_type
                        )
                        if block_type == "TextBlock" and hasattr(block, "text"):
                            text = block.text
                            debug_detailed(
                                "insights_runner", "文本块", text_length=len(text)
                            )
                            # Print text with newline to ensure proper line separation for parsing
                            print(text, flush=True)
                            response_text += text
                        elif block_type == "ToolUseBlock" and hasattr(block, "name"):
                            # Emit tool start marker for UI feedback
                            tool_name = block.name
                            tool_input = ""

                            # Extract a brief description of what the tool is doing
                            if hasattr(block, "input") and block.input:
                                inp = block.input
                                if isinstance(inp, dict):
                                    if "pattern" in inp:
                                        tool_input = f"pattern: {inp['pattern']}"
                                    elif "file_path" in inp:
                                        # Shorten path for display
                                        fp = inp["file_path"]
                                        if len(fp) > 50:
                                            fp = "..." + fp[-47:]
                                        tool_input = fp
                                    elif "path" in inp:
                                        tool_input = inp["path"]

                            current_tool = tool_name
                            print(
                                f"__TOOL_START__:{json.dumps({'name': tool_name, 'input': tool_input})}",
                                flush=True,
                            )

                elif msg_type == "ToolResult":
                    # Tool finished executing
                    if current_tool:
                        print(
                            f"__TOOL_END__:{json.dumps({'name': current_tool})}",
                            flush=True,
                        )
                        current_tool = None

            # Ensure we have a newline at the end
            if response_text and not response_text.endswith("\n"):
                print()

            debug(
                "insights_runner",
                "响应完成",
                response_length=len(response_text),
            )

    except Exception as e:
        print(f"使用 Claude SDK 出错：{e}", file=sys.stderr)
        import traceback

        traceback.print_exc(file=sys.stderr)
        run_simple(project_dir, message, history, images)


def run_simple(
    project_dir: str, message: str, history: list, images: list[dict] | None = None
) -> None:
    """无 SDK 的简单回退模式 - 使用子进程调用 claude CLI。"""
    import subprocess

    if images:
        print(
            "警告：简单模式不支持图片附件，将被跳过。",
            file=sys.stderr,
        )

    system_prompt = build_system_prompt(project_dir)

    # Build conversation context
    conversation_context = ""
    for msg in history[:-1]:
        role = "User" if msg.get("role") == "user" else "Assistant"
        conversation_context += f"\n{role}: {msg['content']}\n"

    # 创建完整提示词
    full_prompt = f"""{system_prompt}

之前的对话：
{conversation_context}

用户：{message}
助手："""

    try:
        # Try to use claude CLI with --print for simple output
        result = subprocess.run(
            ["claude", "--print", "-p", full_prompt],
            capture_output=True,
            text=True,
            cwd=project_dir,
            timeout=120,
        )

        if result.returncode == 0:
            print(result.stdout)
        else:
            # Claude CLI 失败时的回退响应
            print(
                f"抱歉，处理您的请求时遇到问题。"
                f"请确保 Claude CLI 配置正确。\n\n"
                f"您的问题是：{message}\n\n"
                f"根据可用的项目上下文，我可以帮助您：\n"
                f"- 理解代码库结构\n"
                f"- 建议改进方案\n"
                f"- 规划新功能\n\n"
                f"请重试或检查您的 Claude CLI 配置。"
            )

    except subprocess.TimeoutExpired:
        print("请求超时。请尝试更短的查询。")
    except FileNotFoundError:
        print("未找到 Claude CLI。请确保已安装并添加到 PATH。")
    except Exception as e:
        print(f"错误：{e}")


def main():
    parser = argparse.ArgumentParser(description="Insights AI Chat Runner")
    parser.add_argument("--project-dir", required=True, help="Project directory path")
    parser.add_argument("--message", required=True, help="User message")
    parser.add_argument("--history", default="[]", help="JSON conversation history")
    parser.add_argument(
        "--history-file", help="Path to JSON file containing conversation history"
    )
    parser.add_argument(
        "--model",
        default="sonnet",
        help="Model to use (haiku, sonnet, opus, or full model ID)",
    )
    parser.add_argument(
        "--thinking-level",
        default="medium",
        help="Thinking level for extended reasoning (low, medium, high)",
    )
    parser.add_argument(
        "--images-file",
        help="Path to JSON manifest file listing image file paths and MIME types",
    )
    args = parser.parse_args()

    # Validate and sanitize thinking level (handles legacy values like 'ultrathink')
    args.thinking_level = sanitize_thinking_level(args.thinking_level)

    debug_section("insights_runner", "启动洞察聊天")

    project_dir = args.project_dir
    user_message = args.message
    model = args.model
    thinking_level = args.thinking_level

    debug(
        "insights_runner",
        "参数",
        project_dir=project_dir,
        message_length=len(user_message),
        model=model,
        thinking_level=thinking_level,
    )

    # Load history from file if provided, otherwise parse inline JSON
    try:
        if args.history_file:
            debug(
                "insights_runner", "从文件加载历史", file=args.history_file
            )
            with open(args.history_file, encoding="utf-8") as f:
                history = json.load(f)
            debug_detailed(
                "insights_runner",
                "Loaded history from file",
                history_length=len(history),
            )
        else:
            history = json.loads(args.history)
            debug_detailed(
                "insights_runner", "解析内联历史", history_length=len(history)
            )
    except (json.JSONDecodeError, FileNotFoundError, OSError) as e:
        debug_error("insights_runner", f"加载历史失败：{e}")
        history = []

    # 如果提供了清单文件，加载图片
    images = None
    if args.images_file:
        debug("insights_runner", "从清单加载图片", file=args.images_file)
        images = load_images_from_manifest(args.images_file)
        if images:
            debug(
                "insights_runner",
                "已为多模态查询加载图片",
                image_count=len(images),
            )
        else:
            debug("insights_runner", "未从清单中加载有效图片")

    # 运行异步 SDK 函数
    debug("insights_runner", "运行 SDK 查询")
    asyncio.run(
        run_with_sdk(project_dir, user_message, history, model, thinking_level, images)
    )
    debug_success("insights_runner", "查询完成")


if __name__ == "__main__":
    main()
