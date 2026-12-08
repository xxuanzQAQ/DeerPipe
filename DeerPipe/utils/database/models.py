"""🦌管签到与🦌友关系的数据表。"""

from typing import Literal

from sqlalchemy import Index, UniqueConstraint, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import Field, col

from gsuid_core.utils.database.base_models import (
    BaseModel,
    with_read_session,
    with_session,
)

SignMode = Literal["sign", "makeup", "withdraw"]

_IN_CHUNK = 500


class DeerPipeSign(BaseModel, table=True):
    """一人一天一行，count 记录当天累计次数。"""

    __table_args__ = (
        UniqueConstraint("user_id", "bot_id", "sign_date", name="uniq_deerpipe_sign"),
        Index("idx_deerpipe_sign_date", "sign_date"),
    )

    sign_date: str = Field(default="", title="日期 YYYY-MM-DD")
    count: int = Field(default=0, title="当天次数")

    @staticmethod
    async def _select_day(
        session: AsyncSession,
        user_id: str,
        bot_id: str,
        sign_date: str,
    ) -> "DeerPipeSign | None":
        stmt = (
            select(DeerPipeSign)
            .where(col(DeerPipeSign.user_id) == user_id)
            .where(col(DeerPipeSign.bot_id) == bot_id)
            .where(col(DeerPipeSign.sign_date) == sign_date)
        )
        return (await session.execute(stmt)).scalar_one_or_none()

    @staticmethod
    def _next_count(before: int, mode: SignMode, reset: bool) -> int:
        if mode == "sign":
            return before + 1
        if mode == "makeup":
            return before if before > 0 else 1
        if reset:
            return 0
        return before - 1 if before > 0 else 0

    @classmethod
    @with_session
    async def apply(
        cls,
        session: AsyncSession,
        user_id: str,
        bot_id: str,
        sign_date: str,
        mode: SignMode,
        reset: bool = False,
    ) -> tuple[int, bool]:
        """按模式写一次签到，返回（当天最终次数, 是否真的改动了）。"""
        row = await cls._select_day(session, user_id, bot_id, sign_date)
        before = row.count if row is not None else 0
        after = cls._next_count(before, mode, reset)
        if row is None:
            if after == 0:
                return 0, False
            session.add(cls(user_id=user_id, bot_id=bot_id, sign_date=sign_date, count=after))
            return after, True
        if after != before:
            row.count = after
            session.add(row)
        return after, after != before

    @classmethod
    @with_read_session
    async def get_month_counts(
        cls,
        session: AsyncSession,
        user_id: str,
        bot_id: str,
        month: str,
    ) -> dict[int, int]:
        """返回 {几号: 次数}；month 形如 2026-11。"""
        stmt = (
            select(col(cls.sign_date), col(cls.count))
            .where(col(cls.user_id) == user_id)
            .where(col(cls.bot_id) == bot_id)
            .where(col(cls.sign_date).like(f"{month}-%"))
        )
        result = await session.execute(stmt)
        counts: dict[int, int] = {}
        for sign_date, count in result.all():
            if not isinstance(sign_date, str) or not isinstance(count, int):
                continue
            day = _day_of(sign_date)
            if day is not None:
                counts[day] = count
        return counts

    @classmethod
    @with_read_session
    async def get_month_totals(
        cls,
        session: AsyncSession,
        user_ids: list[str],
        bot_id: str,
        month: str,
    ) -> dict[str, int]:
        """批量取这些用户本月的总次数，给榜单用。

        群成员可能上千，SQLite 的 IN 变量上限 999，所以分批查。
        """
        if not user_ids:
            return {}
        totals: dict[str, int] = {}
        for start in range(0, len(user_ids), _IN_CHUNK):
            chunk = user_ids[start : start + _IN_CHUNK]
            stmt = (
                select(col(cls.user_id), func.sum(col(cls.count)))
                .where(col(cls.user_id).in_(chunk))
                .where(col(cls.bot_id) == bot_id)
                .where(col(cls.sign_date).like(f"{month}-%"))
                .group_by(col(cls.user_id))
            )
            result = await session.execute(stmt)
            for user_id, total in result.all():
                if isinstance(user_id, str) and isinstance(total, int):
                    totals[user_id] = total
        return totals


class DeerPipeFriend(BaseModel, table=True):
    """user_id 把 friend_id 当作自己的🦌友（单向关系）。"""

    __table_args__ = (UniqueConstraint("user_id", "bot_id", "friend_id", name="uniq_deerpipe_friend"),)

    friend_id: str = Field(default="", title="🦌友账号")

    @staticmethod
    async def _select_friend(
        session: AsyncSession,
        user_id: str,
        bot_id: str,
        friend_id: str,
    ) -> "DeerPipeFriend | None":
        stmt = (
            select(DeerPipeFriend)
            .where(col(DeerPipeFriend.user_id) == user_id)
            .where(col(DeerPipeFriend.bot_id) == bot_id)
            .where(col(DeerPipeFriend.friend_id) == friend_id)
        )
        return (await session.execute(stmt)).scalar_one_or_none()

    @classmethod
    @with_session
    async def add_friend(
        cls,
        session: AsyncSession,
        user_id: str,
        bot_id: str,
        friend_id: str,
    ) -> bool:
        if friend_id == user_id:
            return False
        row = await cls._select_friend(session, user_id, bot_id, friend_id)
        if row is not None:
            return False
        session.add(cls(user_id=user_id, bot_id=bot_id, friend_id=friend_id))
        return True

    @classmethod
    @with_session
    async def remove_friend(
        cls,
        session: AsyncSession,
        user_id: str,
        bot_id: str,
        friend_id: str,
    ) -> bool:
        row = await cls._select_friend(session, user_id, bot_id, friend_id)
        if row is None:
            return False
        await session.delete(row)
        return True

    @classmethod
    @with_read_session
    async def has_friend(
        cls,
        session: AsyncSession,
        user_id: str,
        bot_id: str,
        friend_id: str,
    ) -> bool:
        return await cls._select_friend(session, user_id, bot_id, friend_id) is not None

    @classmethod
    @with_read_session
    async def list_friends(
        cls,
        session: AsyncSession,
        user_id: str,
        bot_id: str,
    ) -> list[str]:
        stmt = (
            select(col(cls.friend_id))
            .where(col(cls.user_id) == user_id)
            .where(col(cls.bot_id) == bot_id)
            .order_by(col(cls.id))
        )
        result = await session.execute(stmt)
        return [row for row in result.scalars().all() if isinstance(row, str)]


def _day_of(sign_date: str) -> int | None:
    _, _, day_text = sign_date.rpartition("-")
    if not day_text.isdigit():
        return None
    day = int(day_text)
    return day if 1 <= day <= 31 else None
