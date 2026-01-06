from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from llm_usage.common import extra_fields, parse_unix_timestamp, read_json


@dataclass
class ChatGPTAuthor:
    role: str | None
    name: str | None
    metadata: dict[str, Any] | None
    extra: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "ChatGPTAuthor | None":
        if data is None:
            return None
        known = {"role", "name", "metadata"}
        return cls(
            role=data.get("role"),
            name=data.get("name"),
            metadata=data.get("metadata"),
            extra=extra_fields(data, known),
        )


@dataclass
class ChatGPTContent:
    content_type: str | None
    parts: list[Any] | None
    extra: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "ChatGPTContent | None":
        if data is None:
            return None
        known = {"content_type", "parts"}
        return cls(
            content_type=data.get("content_type"),
            parts=data.get("parts"),
            extra=extra_fields(data, known),
        )


@dataclass
class ChatGPTMessage:
    id: str | None
    author: ChatGPTAuthor | None
    create_time: datetime | None
    update_time: datetime | None
    content: ChatGPTContent | None
    status: str | None
    end_turn: bool | None
    weight: float | None
    metadata: dict[str, Any] | None
    recipient: str | None
    channel: str | None
    extra: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "ChatGPTMessage | None":
        if data is None:
            return None
        known = {
            "id",
            "author",
            "create_time",
            "update_time",
            "content",
            "status",
            "end_turn",
            "weight",
            "metadata",
            "recipient",
            "channel",
        }
        return cls(
            id=data.get("id"),
            author=ChatGPTAuthor.from_dict(data.get("author")),
            create_time=parse_unix_timestamp(data.get("create_time")),
            update_time=parse_unix_timestamp(data.get("update_time")),
            content=ChatGPTContent.from_dict(data.get("content")),
            status=data.get("status"),
            end_turn=data.get("end_turn"),
            weight=data.get("weight"),
            metadata=data.get("metadata"),
            recipient=data.get("recipient"),
            channel=data.get("channel"),
            extra=extra_fields(data, known),
        )


@dataclass
class ChatGPTNode:
    id: str | None
    message: ChatGPTMessage | None
    parent: str | None
    children: list[str]
    extra: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, node_id: str, data: dict[str, Any]) -> "ChatGPTNode":
        known = {"id", "message", "parent", "children"}
        children = data.get("children") or []
        return cls(
            id=data.get("id") or node_id,
            message=ChatGPTMessage.from_dict(data.get("message")),
            parent=data.get("parent"),
            children=list(children),
            extra=extra_fields(data, known),
        )


@dataclass
class ChatGPTConversation:
    id: str | None
    conversation_id: str | None
    title: str | None
    create_time: datetime | None
    update_time: datetime | None
    mapping: dict[str, ChatGPTNode]
    current_node: str | None
    default_model_slug: str | None
    is_archived: bool | None
    is_starred: bool | None
    extra: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ChatGPTConversation":
        known = {
            "id",
            "conversation_id",
            "title",
            "create_time",
            "update_time",
            "mapping",
            "current_node",
            "default_model_slug",
            "is_archived",
            "is_starred",
        }
        mapping_raw = data.get("mapping") or {}
        mapping = {
            node_id: ChatGPTNode.from_dict(node_id, node_data)
            for node_id, node_data in mapping_raw.items()
        }
        return cls(
            id=data.get("id"),
            conversation_id=data.get("conversation_id"),
            title=data.get("title"),
            create_time=parse_unix_timestamp(data.get("create_time")),
            update_time=parse_unix_timestamp(data.get("update_time")),
            mapping=mapping,
            current_node=data.get("current_node"),
            default_model_slug=data.get("default_model_slug"),
            is_archived=data.get("is_archived"),
            is_starred=data.get("is_starred"),
            extra=extra_fields(data, known),
        )


@dataclass
class ChatGPTExport:
    conversations: list[ChatGPTConversation]

    @classmethod
    def from_json(cls, data: list[dict[str, Any]]) -> "ChatGPTExport":
        return cls([ChatGPTConversation.from_dict(item) for item in data])

    @classmethod
    def from_file(cls, path: str | Path) -> "ChatGPTExport":
        data = read_json(path)
        return cls.from_json(data)
