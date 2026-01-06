from __future__ import annotations

import calendar
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Iterable

from llm_usage.chatgpt.models import ChatGPTExport
from llm_usage.claude.models import ClaudeExport


@dataclass(frozen=True)
class TimeSeriesPoint:
    label: str
    count: int


@dataclass(frozen=True)
class AlignedSeries:
    labels: list[str]
    values: list[int]


@dataclass(frozen=True)
class ProjectionInfo:
    label: str
    days_observed: int
    days_in_month: int
    original_count: int
    projected_count: int


def _normalize_timestamp(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _bucket_label(value: datetime, granularity: str) -> str:
    normalized = _normalize_timestamp(value)
    if granularity == "day":
        return normalized.date().isoformat()
    if granularity == "week":
        iso = normalized.isocalendar()
        return f"{iso.year:04d}-W{iso.week:02d}"
    if granularity == "month":
        return f"{normalized.year:04d}-{normalized.month:02d}"
    raise ValueError(f"Unsupported granularity: {granularity}")


def series_from_timestamps(
    timestamps: Iterable[datetime], granularity: str
) -> list[TimeSeriesPoint]:
    counts: Counter[str] = Counter()
    for value in timestamps:
        counts[_bucket_label(value, granularity)] += 1
    return [
        TimeSeriesPoint(label=label, count=counts[label])
        for label in sorted(counts.keys())
    ]


def align_series(series: list[TimeSeriesPoint]) -> dict[str, int]:
    return {point.label: point.count for point in series}


def combine_series(series_list: list[list[TimeSeriesPoint]]) -> list[TimeSeriesPoint]:
    combined: Counter[str] = Counter()
    for series in series_list:
        combined.update(align_series(series))
    return [
        TimeSeriesPoint(label=label, count=combined[label])
        for label in sorted(combined.keys())
    ]


def align_series_list(series_list: list[list[TimeSeriesPoint]]) -> list[AlignedSeries]:
    label_set: set[str] = set()
    mapped = [align_series(series) for series in series_list]
    for series_map in mapped:
        label_set.update(series_map.keys())
    labels = sorted(label_set)
    aligned: list[AlignedSeries] = []
    for series_map in mapped:
        values = [series_map.get(label, 0) for label in labels]
        aligned.append(AlignedSeries(labels=labels, values=values))
    return aligned


def latest_timestamp(timestamps: Iterable[datetime]) -> datetime | None:
    latest: datetime | None = None
    for value in timestamps:
        if latest is None or value > latest:
            latest = value
    return latest


def project_current_month(
    series: list[TimeSeriesPoint], cutoff: datetime | None
) -> tuple[list[TimeSeriesPoint], ProjectionInfo | None]:
    if not series or cutoff is None:
        return series, None
    cutoff_norm = _normalize_timestamp(cutoff)
    label = f"{cutoff_norm.year:04d}-{cutoff_norm.month:02d}"
    if series[-1].label != label:
        return series, None
    days_in_month = calendar.monthrange(cutoff_norm.year, cutoff_norm.month)[1]
    days_observed = cutoff_norm.day
    if days_observed >= days_in_month:
        return series, None
    original = series[-1].count
    projected = max(
        original, int(round(original * (days_in_month / days_observed)))
    )
    updated = list(series)
    updated[-1] = TimeSeriesPoint(label=label, count=projected)
    info = ProjectionInfo(
        label=label,
        days_observed=days_observed,
        days_in_month=days_in_month,
        original_count=original,
        projected_count=projected,
    )
    return updated, info


def chatgpt_conversation_timestamps(export: ChatGPTExport) -> list[datetime]:
    return [
        convo.create_time
        for convo in export.conversations
        if convo.create_time is not None
    ]


def chatgpt_message_timestamps(
    export: ChatGPTExport, roles: set[str] | None = None
) -> list[datetime]:
    timestamps: list[datetime] = []
    for convo in export.conversations:
        for node in convo.mapping.values():
            message = node.message
            if message is None or message.create_time is None:
                continue
            if roles and message.author and message.author.role not in roles:
                continue
            timestamps.append(message.create_time)
    return timestamps


def claude_conversation_timestamps(export: ClaudeExport) -> list[datetime]:
    return [
        convo.created_at
        for convo in export.conversations
        if convo.created_at is not None
    ]


def claude_message_timestamps(
    export: ClaudeExport, senders: set[str] | None = None
) -> list[datetime]:
    timestamps: list[datetime] = []
    for convo in export.conversations:
        for message in convo.chat_messages:
            if message.created_at is None:
                continue
            if senders and message.sender not in senders:
                continue
            timestamps.append(message.created_at)
    return timestamps
