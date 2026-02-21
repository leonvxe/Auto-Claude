"""
@AI_Context_Anchor
[Goal]: 解析 LM Studio 服务器日志，提取对话上下文（用户输入和模型回复）
[Strategy]: 基于行特征的状态机模式，准确识别多行 JSON 边界
[I/O]: 读取日志文件 -> 输出结构化对话记录
[Constraint]: 处理大文件流式读取，避免内存溢出
"""

import json
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class ConversationTurn:
    """单次对话回合"""
    timestamp: datetime
    model: str
    user_messages: list[str] = field(default_factory=list)
    assistant_response: str = ""
    usage: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp.isoformat(),
            "model": self.model,
            "user_messages": self.user_messages,
            "assistant_response": self.assistant_response,
            "usage": self.usage,
        }


class LMStudioLogParser:
    """LM Studio 日志解析器"""

    # 新日志条目的模式
    NEW_LOG_PATTERN = re.compile(r'^\[\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\]\[(DEBUG|INFO|WARN|ERROR)\]')

    def __init__(self, log_path: str | Path):
        self.log_path = Path(log_path)
        self.turns: list[ConversationTurn] = []

    def parse(self) -> list[ConversationTurn]:
        """解析整个日志文件"""
        self.turns = []

        with open(self.log_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        i = 0
        while i < len(lines):
            line = lines[i].rstrip('\n\r')

            # 检查是否是请求开始行
            if '[DEBUG] Received request: POST to /v1/messages with body' in line:
                # 提取时间戳和 JSON 开始部分
                match = re.match(r'^(\[\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\])', line)
                if match:
                    timestamp_str = match.group(1)
                    # 找到 body 后面的内容
                    body_idx = line.find('with body')
                    if body_idx > 0:
                        json_start = line[body_idx + 10:]  # "with body " 后面

                        # 累积多行 JSON
                        json_lines = [json_start]
                        i += 1
                        brace_depth = json_start.count('{') - json_start.count('}')

                        # 继续读取直到括号平衡或遇到新日志条目
                        while i < len(lines):
                            next_line = lines[i].rstrip('\n\r')

                            # 检查是否是新日志条目
                            if self.NEW_LOG_PATTERN.match(next_line):
                                break

                            json_lines.append(next_line)
                            brace_depth += next_line.count('{') - next_line.count('}')
                            i += 1

                            if brace_depth <= 0:
                                break

                        # 尝试解析完整的 JSON
                        full_json = '\n'.join(json_lines)

                        try:
                            request_data = json.loads(full_json)
                            turn = self._extract_request_info(timestamp_str, request_data)
                            if turn:
                                self.turns.append(turn)
                        except json.JSONDecodeError as e:
                            print(f"[警告] 无法解析请求 JSON: {e}")
                            print(f"  已处理行数: {len(json_lines)}")
                continue

            # 检查是否是响应包
            response_match = re.match(
                r'^\[\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\]\[INFO\]\[([^\]]+)\] Generated packet: (.+)',
                line
            )
            if response_match and self.turns:
                model, json_str = response_match.groups()
                try:
                    packet = json.loads(json_str)
                    self._process_response_packet(self.turns[-1], packet)
                except json.JSONDecodeError:
                    pass

            i += 1

        return self.turns

    def _extract_request_info(self, timestamp_str: str, request_data: dict) -> ConversationTurn | None:
        """从请求数据中提取信息"""
        try:
            # 解析时间戳 [2026-02-21 21:07:54] -> datetime
            timestamp = datetime.strptime(timestamp_str, '[%Y-%m-%d %H:%M:%S]')
            model = request_data.get('model', 'unknown')

            # 提取用户消息
            user_messages = []
            messages = request_data.get('messages', [])

            for msg in messages:
                role = msg.get('role', '')
                content = msg.get('content', [])

                if role == 'user':
                    texts = self._extract_text_content(content)
                    user_messages.extend(texts)
                elif role == 'assistant':
                    # 记录历史助手回复
                    texts = self._extract_text_content(content)
                    if texts:
                        user_messages.append(f"[历史助手回复] {texts[0][:200]}...")

            return ConversationTurn(
                timestamp=timestamp,
                model=model,
                user_messages=user_messages,
            )
        except Exception as e:
            print(f"[警告] 提取请求信息时出错: {e}")
            return None

    def _extract_text_content(self, content: Any) -> list[str]:
        """从 content 字段提取文本"""
        texts = []

        if isinstance(content, list):
            # 处理多模态内容数组
            for item in content:
                if isinstance(item, dict) and item.get('type') == 'text':
                    text = item.get('text', '')
                    if text.strip():
                        texts.append(text)
        elif isinstance(content, str):
            if content.strip():
                texts.append(content)

        return texts

    def _process_response_packet(self, turn: ConversationTurn, packet: dict):
        """处理响应包"""
        packet_type = packet.get('type')

        if packet_type == 'content_block_delta':
            # 累积文本增量
            delta = packet.get('delta', {})
            if delta.get('type') == 'text_delta':
                text = delta.get('text', '')
                turn.assistant_response += text

        elif packet_type == 'message_delta':
            # 提取使用统计
            usage = packet.get('usage', {})
            turn.usage = {
                'input_tokens': usage.get('input_tokens', 0),
                'output_tokens': usage.get('output_tokens', 0),
                'cache_read_input_tokens': usage.get('cache_read_input_tokens', 0),
            }

    def export_to_json(self, output_path: str | Path) -> None:
        """导出解析结果到 JSON 文件"""
        output_path = Path(output_path)
        data = {
            "log_file": str(self.log_path),
            "total_turns": len(self.turns),
            "conversations": [turn.to_dict() for turn in self.turns],
        }
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"\n已导出到: {output_path}")

    def print_summary(self):
        """打印对话摘要"""
        print(f"\n{'='*80}")
        print(f"日志文件: {self.log_path}")
        print(f"对话回合数: {len(self.turns)}")
        print(f"{'='*80}\n")

        for i, turn in enumerate(self.turns, 1):
            print(f"\n{'─'*80}")
            print(f"【对话 {i}】时间: {turn.timestamp}")
            print(f"模型: {turn.model}")
            if turn.usage:
                print(f"Token 使用: 输入 {turn.usage.get('input_tokens', 0)}, "
                      f"输出 {turn.usage.get('output_tokens', 0)}, "
                      f"缓存读取 {turn.usage.get('cache_read_input_tokens', 0)}")
            print(f"{'─'*80}")

            # 打印用户消息
            print("\n[用户输入]:")
            for j, msg in enumerate(turn.user_messages, 1):
                if len(turn.user_messages) > 1:
                    print(f"\n  --- 片段 {j} ---")
                else:
                    print()

                # 处理 system-reminder，只显示关键信息
                display_msg = self._format_message_for_display(msg)
                print(display_msg)

            # 打印助手回复
            print(f"\n[助手回复]:")
            print(f"  {turn.assistant_response}")

    def _format_message_for_display(self, msg: str, max_length: int = 800) -> str:
        """格式化消息以便显示"""
        lines = msg.split('\n')
        formatted_lines = []

        for line in lines:
            # 跳过空的 system-reminder
            if '<system-reminder>' in line and len(line) < 50:
                continue
            formatted_lines.append(line)

        result = '\n'.join(formatted_lines)

        # 截断过长内容
        if len(result) > max_length:
            result = result[:max_length] + f"\n  ... [还有 {len(result) - max_length} 字符]"

        # 添加缩进
        return '  ' + result.replace('\n', '\n  ')


def main():
    """主函数"""
    log_file = "C:/Users/Administrator/.lmstudio/server-logs/2026-02/2026-02-21.1.log"

    parser = LMStudioLogParser(log_file)
    parser.parse()
    parser.print_summary()

    # 可选：导出到 JSON
    # parser.export_to_json("conversation_export.json")


if __name__ == "__main__":
    main()
