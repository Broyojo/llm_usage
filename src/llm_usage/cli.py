from __future__ import annotations

import argparse

from llm_usage.analytics import (
    align_series_list,
    chatgpt_conversation_timestamps,
    chatgpt_message_timestamps,
    claude_conversation_timestamps,
    claude_message_timestamps,
    combine_series,
    latest_timestamp,
    project_current_month,
    ProjectionInfo,
    series_from_timestamps,
)
from llm_usage.chatgpt import ChatGPTExport
from llm_usage.claude import ClaudeExport
from llm_usage.plotting import plot_usage_series


def _print_series(
    title: str, series: list, projection: ProjectionInfo | None = None
) -> None:
    print(title)
    if not series:
        print("  (no data)")
        return
    for point in series:
        print(f"  {point.label}  {point.count}")
    if projection is not None:
        info = projection
        print(
            "  (projected"
            f" {info.label} using {info.days_observed}/{info.days_in_month} days:"
            f" {info.original_count} -> {info.projected_count})"
        )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Analyze LLM exports.")
    parser.add_argument(
        "--chatgpt-path",
        default="./data/chatgpt/conversations.json",
        help="Path to ChatGPT conversations.json.",
    )
    parser.add_argument(
        "--claude-path",
        default="./data/claude/conversations.json",
        help="Path to Claude conversations.json.",
    )
    parser.add_argument(
        "--granularity",
        choices=("day", "week", "month"),
        default="month",
        help="Time bucket size for time series output.",
    )
    parser.add_argument(
        "--plot-path",
        help="If set, save a usage plot to this path.",
    )
    parser.add_argument(
        "--plot-kind",
        choices=("messages", "conversations"),
        default="messages",
        help="Which series to plot when using --plot-path.",
    )
    args = parser.parse_args(argv)

    chatgpt = ChatGPTExport.from_file(args.chatgpt_path)
    claude = ClaudeExport.from_file(args.claude_path)

    chatgpt_convos = chatgpt_conversation_timestamps(chatgpt)
    chatgpt_messages = chatgpt_message_timestamps(chatgpt)
    claude_convos = claude_conversation_timestamps(claude)
    claude_messages = claude_message_timestamps(claude)

    chatgpt_convo_series = series_from_timestamps(chatgpt_convos, args.granularity)
    chatgpt_message_series = series_from_timestamps(chatgpt_messages, args.granularity)
    claude_convo_series = series_from_timestamps(claude_convos, args.granularity)
    claude_message_series = series_from_timestamps(claude_messages, args.granularity)

    chatgpt_convo_projection = None
    chatgpt_message_projection = None
    claude_convo_projection = None
    claude_message_projection = None

    if args.granularity == "month":
        chatgpt_convo_series, chatgpt_convo_projection = project_current_month(
            chatgpt_convo_series, latest_timestamp(chatgpt_convos)
        )
        chatgpt_message_series, chatgpt_message_projection = project_current_month(
            chatgpt_message_series, latest_timestamp(chatgpt_messages)
        )
        claude_convo_series, claude_convo_projection = project_current_month(
            claude_convo_series, latest_timestamp(claude_convos)
        )
        claude_message_series, claude_message_projection = project_current_month(
            claude_message_series, latest_timestamp(claude_messages)
        )

    print(f"ChatGPT conversations: {len(chatgpt.conversations)}")
    print(f"ChatGPT messages: {len(chatgpt_messages)}")
    _print_series(
        f"ChatGPT conversations by {args.granularity}:",
        chatgpt_convo_series,
        chatgpt_convo_projection,
    )
    _print_series(
        f"ChatGPT messages by {args.granularity}:",
        chatgpt_message_series,
        chatgpt_message_projection,
    )
    print(f"Claude conversations: {len(claude.conversations)}")
    print(f"Claude messages: {len(claude_messages)}")
    _print_series(
        f"Claude conversations by {args.granularity}:",
        claude_convo_series,
        claude_convo_projection,
    )
    _print_series(
        f"Claude messages by {args.granularity}:",
        claude_message_series,
        claude_message_projection,
    )

    if args.plot_path:
        if args.plot_kind == "messages":
            chatgpt_series = chatgpt_message_series
            claude_series = claude_message_series
            title = f"LLM messages by {args.granularity}"
            projected = chatgpt_message_projection or claude_message_projection
        else:
            chatgpt_series = chatgpt_convo_series
            claude_series = claude_convo_series
            title = f"LLM conversations by {args.granularity}"
            projected = chatgpt_convo_projection or claude_convo_projection
        if args.granularity == "month" and projected is not None:
            title = f"{title} (projected current month)"
        total_series = combine_series([chatgpt_series, claude_series])
        aligned = align_series_list([chatgpt_series, claude_series, total_series])
        labels = aligned[0].labels
        plot_usage_series(
            labels=labels,
            chatgpt_values=aligned[0].values,
            claude_values=aligned[1].values,
            total_values=aligned[2].values,
            output_path=args.plot_path,
            title=title,
        )


if __name__ == "__main__":
    main()
