"""签到命令共用的日期与昵称工具。"""

from datetime import date

from gsuid_core.models import Event


def month_key(day: date) -> str:
    """2026-11 这类月份前缀，用于按自然月聚合。"""
    return f"{day.year:04d}-{day.month:02d}"


def date_key(day: date) -> str:
    return day.isoformat()


def sender_name(ev: Event) -> str:
    """群名片优先，其次昵称；都没有时退回账号。"""
    sender = ev.sender
    for key in ("card", "nickname"):
        if key in sender:
            value = sender[key]
            if isinstance(value, str) and value.strip():
                return value.strip()
    return ev.user_id


def parse_day_arg(text: str) -> int | None:
    """把命令参数解析成“本月第几天”，非法返回 None。"""
    value = text.strip()
    if not value.isdigit():
        return None
    day = int(value)
    return day if day > 0 else None
