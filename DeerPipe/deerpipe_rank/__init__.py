"""🦌管排行榜：按群成员聚合本月次数。"""

from datetime import date

from gsuid_core.ai_core.trigger_bridge import ai_return
from gsuid_core.bot import Bot
from gsuid_core.models import Event
from gsuid_core.segment import MessageSegment
from gsuid_core.sv import SV

from ..utils.database.models import DeerPipeSign
from ..utils.helpers import month_key
from ..utils.members import group_user_names
from ..utils.render import RankRow, render_rank

sv_rank = SV("🦌管排行榜")

MAX_ROWS = 20


@sv_rank.on_fullmatch(
    ("🦌榜", "鹿榜", "戒🦌榜", "戒鹿榜"),
    to_ai="""查看本群本月的🦌管排行榜（图片）。发“戒🦌榜”看次数最少的排行。
    当用户问“本群谁最猛”“群里🦌榜”“戒🦌排名”时调用。

    Args:
        text: 无需参数，留空即可
    """,
    covers=["🦌管", "排行", "榜单", "群排行"],
    aliases=["🦌管·群排行榜"],
)
async def deer_rank(bot: Bot, ev: Event) -> None:
    if not ev.group_id:
        ai_return("排行榜只能在群里查看。")
        return await bot.send("🦌榜只能在群里看哦~")

    today = date.today()
    names = await group_user_names(ev.group_id)
    if not names:
        ai_return("群里还没有任何成员记录，无法生成榜单。")
        return await bot.send("还没有记录到本群成员，先在群里说句话再来吧~")

    totals = await DeerPipeSign.get_month_totals(list(names), ev.bot_id, month_key(today))
    if not totals:
        ai_return("本月还没有人签到，榜单为空。")
        return await bot.send("本月还没有人上榜呢~")

    withdrawal = "戒" in ev.raw_text
    ordered = sorted(totals.items(), key=lambda item: item[1], reverse=not withdrawal)
    rows = [
        RankRow(order=index + 1, name=names.get(user_id, user_id), count=count)
        for index, (user_id, count) in enumerate(ordered[:MAX_ROWS])
    ]
    title = "戒鹿" if withdrawal else "鹿管"
    ai_return(
        f"{today.month} 月{title}榜（本群）：" + "、".join(f"{row.order}.{row.name} {row.count} 次" for row in rows[:5])
    )
    img = await render_rank(rows, today.month, title)
    await bot.send(MessageSegment.image(img))
