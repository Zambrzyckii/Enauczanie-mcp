from .formatting import compact, cut, format_datetime, full_text

PREVIEW_LIMIT = 200
MESSAGE_LIMIT = 2_000
_TYPES = {1: "private", 2: "group", 3: "self"}


def _sender(user_id: int, names: dict[int, str], me: int) -> str:
    return "you" if user_id == me else names.get(user_id, str(user_id))


def summarize_conversation(conversation: dict, me: int) -> tuple[int, dict]:
    names = {m["id"]: m["fullname"] for m in conversation.get("members") or []}
    others = [name for user_id, name in names.items() if user_id != me]
    last = (conversation.get("messages") or [{}])[0]
    preview, _ = cut(full_text(last.get("text", "")), PREVIEW_LIMIT)
    return last.get("timecreated", 0), compact(
        {
            "conversation_id": conversation["id"],
            "type": _TYPES.get(conversation.get("type")),
            "with": ", ".join(others) or conversation.get("name"),
            "last_message": preview,
            "last_from": _sender(last["useridfrom"], names, me) if last else None,
            "last_date": format_datetime(last.get("timecreated")),
            "unread": conversation.get("unreadcount"),
            "favourite": conversation.get("isfavourite") or None,
            "muted": conversation.get("ismuted") or None,
        }
    )


def summarize_message(message: dict, names: dict[int, str], me: int) -> dict:
    text, truncated = cut(full_text(message.get("text", "")), MESSAGE_LIMIT)
    return compact(
        {
            "from": _sender(message["useridfrom"], names, me),
            "date": format_datetime(message.get("timecreated")),
            "text": text,
            "text_truncated": truncated or None,
        }
    )
