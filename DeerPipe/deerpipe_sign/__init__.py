"""🦌管签到：签到 / 补签 / 戒除 / 看面板 / 帮🦌。"""

from datetime import date

from gsuid_core.ai_core.trigger_bridge import ai_return
from gsuid_core.bot import Bot
from gsuid_core.models import Event
from gsuid_core.segment import MessageSegment
from gsuid_core.sv import SV

from ..utils.database.models import DeerPipeFriend, DeerPipeSign
from ..utils.helpers import date_key, month_key, parse_day_arg, sender_name
from ..utils.members import group_user_names
from ..utils.render import render_panel

sv_deer = SV("🦌管签到")


@sv_deer.on_fullmatch(
    ("🦌", "鹿"),
    to_ai="""今天🦌一发并返回本月签到月历面板（图片）。
    当用户单独发“🦌”/“鹿”，或对你说“帮我签个到”“今天来一发”“打卡”时调用。

    Args:
        text: 无需参数，留空即可
    """,
    covers=["🦌管", "签到", "打卡", "月历面板"],
    aliases=["🦌管·今日签到"],
)
async def deer_sign(bot: Bot, ev: Event) -> None:
    today = date.today()
    count, _ = await DeerPipeSign.apply(ev.user_id, ev.bot_id, date_key(today), "sign")
    counts = await DeerPipeSign.get_month_counts(ev.user_id, ev.bot_id, month_key(today))
    ai_return(f"签到成功：今天是第 {count} 次，本月共 {sum(counts.values())} 次。")
    img = await render_panel(today, sender_name(ev), counts)
    await bot.send(["成功🦌了", MessageSegment.image(img)])


@sv_deer.on_command(
    ("看🦌", "看鹿"),
    to_ai="""查看自己或别人的本月签到月历面板（图片）。
    当用户说“看看我的🦌面板”“他的签到记录”并 @ 对方时调用。

    Args:
        text: 无需参数；要查看别人时由用户 @ 对方，留空即看自己
    """,
    covers=["🦌管", "签到面板", "月历", "记录"],
    aliases=["🦌管·查看面板"],
)
async def view_panel(bot: Bot, ev: Event) -> None:
    target_id = ev.at if ev.at else ev.user_id
    today = date.today()
    counts = await DeerPipeSign.get_month_counts(target_id, ev.bot_id, month_key(today))

    if target_id == ev.user_id:
        name = sender_name(ev)
        if not counts:
            ai_return("用户本月还没有签到过。")
            return await bot.send("你本月还没有🦌过呢~")
    else:
        names = await group_user_names(ev.group_id)
        name = names.get(target_id, target_id)
        if not counts:
            ai_return(f"{name} 本月还没有签到过。")
            return await bot.send("ta本月还没有🦌过呢~")

    ai_return(f"{name} 本月共 {sum(counts.values())} 次，签到日期：{sorted(counts)}。")
    img = await render_panel(today, name, counts)
    await bot.send(["🦌面板如下：", MessageSegment.image(img)])


@sv_deer.on_prefix(
    ("补🦌", "补鹿"),
    to_ai="""补签本月某一天（该天必须还没🦌过）。
    当用户说“帮我补一下 3 号”“补签昨天”时调用。

    Args:
        text: 本月第几天，纯数字，例如 "3"、"15"，不能超过今天
    """,
    covers=["🦌管", "补签", "补卡"],
    aliases=["🦌管·补签"],
)
async def makeup_day(bot: Bot, ev: Event) -> None:
    today = date.today()
    day = parse_day_arg(ev.text)
    if day is None or day > today.day:
        ai_return("补签日期不合法：只能是本月已经过去的日子。")
        return await bot.send("请输入本月已过去的日期，例如：补🦌 3")

    sign_date = date(today.year, today.month, day).isoformat()
    count, changed = await DeerPipeSign.apply(ev.user_id, ev.bot_id, sign_date, "makeup")
    counts = await DeerPipeSign.get_month_counts(ev.user_id, ev.bot_id, month_key(today))
    if changed:
        text = "成功补🦌"
        ai_return(f"补签成功：{day} 号记为第 {count} 次，本月共 {sum(counts.values())} 次。")
    else:
        text = "只能补🦌没有🦌的日子捏"
        ai_return(f"补签失败：{day} 号已经🦌过了，不能重复补。")
    img = await render_panel(today, sender_name(ev), counts)
    await bot.send([text, MessageSegment.image(img)])


@sv_deer.on_regex(
    r"^戒(?:🦌|鹿)\s*(?P<day>\d*)$",
    to_ai="""戒掉本月某一天（或今天）的一次🦌，用于抵消。
    当用户说“戒了”“撤销今天这一发”“今天不🦌了”时调用。

    Args:
        text: 可选，本月第几天，纯数字，例如 "3"；留空表示今天
    """,
    covers=["🦌管", "戒除", "撤销"],
    aliases=["🦌管·戒除"],
)
async def withdraw_day(bot: Bot, ev: Event) -> None:
    today = date.today()
    raw_day = ev.regex_dict["day"] if "day" in ev.regex_dict else ""
    if raw_day:
        day = int(raw_day)
        if day < 1 or day > today.day:
            ai_return("戒除日期不合法：只能是本月已经过去的日子。")
            return await bot.send("请输入本月已过去的日期，例如：戒🦌 3")
    else:
        day = today.day

    reset = day != today.day
    sign_date = date(today.year, today.month, day).isoformat()
    count, changed = await DeerPipeSign.apply(
        ev.user_id,
        ev.bot_id,
        sign_date,
        "withdraw",
        reset=reset,
    )
    counts = await DeerPipeSign.get_month_counts(ev.user_id, ev.bot_id, month_key(today))
    if changed:
        text = "成功戒🦌了"
        ai_return(f"戒除成功：{day} 号现在剩 {count} 次，本月共 {sum(counts.values())} 次。")
    else:
        text = "这天还没有🦌过呢，戒不了"
        ai_return(f"戒除失败：{day} 号本来就没有记录。")
    img = await render_panel(today, sender_name(ev), counts)
    await bot.send([text, MessageSegment.image(img)])


@sv_deer.on_command(
    ("帮🦌", "帮鹿"),
    to_ai="""帮自己的🦌友签到一次（需先把对方添加为🦌友）。
    当用户说“帮我朋友🦌一下”“替 TA 签到”并 @ 对方时调用。

    Args:
        text: 🦌友账号；也可由用户 @ 对方，二者取其一
    """,
    covers=["🦌管", "帮🦌", "帮朋友签到"],
    aliases=["🦌管·帮好友签到"],
)
async def help_deer(bot: Bot, ev: Event) -> None:
    target_id = ev.at if ev.at else ev.text.strip()
    if not target_id.isdigit():
        ai_return("没有识别到🦌友：需要 @ 对方或提供对方账号。")
        return await bot.send("无法获取到🦌友信息，请 @ 对方或直接发送对方账号，例如：帮🦌 123456789")

    if not await DeerPipeFriend.has_friend(ev.user_id, ev.bot_id, target_id):
        ai_return(f"{target_id} 不在用户的🦌友列表里，需要先用添加🦌友把对方加进来。")
        return await bot.send("ta 不是你的🦌友哦！\n先用 `添加🦌友 @ta` 把 ta 加为你的🦌友吧。")

    today = date.today()
    count, _ = await DeerPipeSign.apply(target_id, ev.bot_id, date_key(today), "sign")
    counts = await DeerPipeSign.get_month_counts(target_id, ev.bot_id, month_key(today))
    names = await group_user_names(ev.group_id)
    target_name = names.get(target_id, target_id)
    ai_return(f"已帮 {target_name} 签到：今天第 {count} 次，本月共 {sum(counts.values())} 次。")
    img = await render_panel(today, target_name, counts)
    await bot.send([f"{sender_name(ev)}成功帮助🦌友 {target_name} 🦌了一发", MessageSegment.image(img)])
