from __future__ import annotations

from llm_usage.chatgpt import ChatGPTExport
from llm_usage.claude import ClaudeExport


def main(
    chatgpt_path: str = "./data/chatgpt/conversations.json",
    claude_path: str = "./data/claude/conversations.json",
) -> None:
    chatgpt = ChatGPTExport.from_file(chatgpt_path)
    claude = ClaudeExport.from_file(claude_path)
    print(f"ChatGPT conversations: {len(chatgpt.conversations)}")
    print(f"Claude conversations: {len(claude.conversations)}")


if __name__ == "__main__":
    main()
