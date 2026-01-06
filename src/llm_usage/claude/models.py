from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from llm_usage.common import extra_fields, parse_iso_datetime, read_json


@dataclass
class ClaudeAccount:
    uuid: str | None
    extra: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "ClaudeAccount | None":
        if data is None:
            return None
        known = {"uuid"}
        return cls(uuid=data.get("uuid"), extra=extra_fields(data, known))


@dataclass
class ClaudeContentBlock:
    type: str | None
    text: str | None
    start_timestamp: datetime | None
    stop_timestamp: datetime | None
    flags: Any
    citations: list[Any] | None
    extra: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ClaudeContentBlock":
        known = {
            "type",
            "text",
            "start_timestamp",
            "stop_timestamp",
            "flags",
            "citations",
        }
        return cls(
            type=data.get("type"),
            text=data.get("text"),
            start_timestamp=parse_iso_datetime(data.get("start_timestamp")),
            stop_timestamp=parse_iso_datetime(data.get("stop_timestamp")),
            flags=data.get("flags"),
            citations=data.get("citations"),
            extra=extra_fields(data, known),
        )


@dataclass
class ClaudeMessage:
    uuid: str | None
    text: str | None
    content: list[ClaudeContentBlock]
    sender: str | None
    created_at: datetime | None
    updated_at: datetime | None
    attachments: list[Any]
    files: list[Any]
    extra: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ClaudeMessage":
        known = {
            "uuid",
            "text",
            "content",
            "sender",
            "created_at",
            "updated_at",
            "attachments",
            "files",
        }
        content_raw = data.get("content") or []
        return cls(
            uuid=data.get("uuid"),
            text=data.get("text"),
            content=[ClaudeContentBlock.from_dict(block) for block in content_raw],
            sender=data.get("sender"),
            created_at=parse_iso_datetime(data.get("created_at")),
            updated_at=parse_iso_datetime(data.get("updated_at")),
            attachments=list(data.get("attachments") or []),
            files=list(data.get("files") or []),
            extra=extra_fields(data, known),
        )


@dataclass
class ClaudeConversation:
    uuid: str | None
    name: str | None
    summary: str | None
    created_at: datetime | None
    updated_at: datetime | None
    account: ClaudeAccount | None
    chat_messages: list[ClaudeMessage]
    extra: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ClaudeConversation":
        known = {
            "uuid",
            "name",
            "summary",
            "created_at",
            "updated_at",
            "account",
            "chat_messages",
        }
        messages_raw = data.get("chat_messages") or []
        return cls(
            uuid=data.get("uuid"),
            name=data.get("name"),
            summary=data.get("summary"),
            created_at=parse_iso_datetime(data.get("created_at")),
            updated_at=parse_iso_datetime(data.get("updated_at")),
            account=ClaudeAccount.from_dict(data.get("account")),
            chat_messages=[ClaudeMessage.from_dict(msg) for msg in messages_raw],
            extra=extra_fields(data, known),
        )


@dataclass
class ClaudeExport:
    conversations: list[ClaudeConversation]

    @classmethod
    def from_json(cls, data: list[dict[str, Any]]) -> "ClaudeExport":
        return cls([ClaudeConversation.from_dict(item) for item in data])

    @classmethod
    def from_file(cls, path: str | Path) -> "ClaudeExport":
        data = read_json(path)
        return cls.from_json(data)
