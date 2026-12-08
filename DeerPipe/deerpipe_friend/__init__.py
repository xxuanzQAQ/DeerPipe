"""🦌友：添加 / 绝交 / 查看。"""

from gsuid_core.ai_core.trigger_bridge import ai_return
from gsuid_core.bot import Bot
from gsuid_core.models import Event
from gsuid_core.segment import MessageSegment
from gsuid_core.sv import SV

from ..utils.database.models import DeerPipeFriend
from ..utils.helpers import sender_name
from ..utils.members import group_user_names
from ..utils.render import FriendRow, render_friends

sv_friend = SV("🦌友管理")


async def _friend_rows(ev: Event, owner_id: str) -> list[FriendRow]:
    friend_ids = await DeerPipeFriend.list_friends(owner_id, ev.bot_id)
    if not friend_ids:
        return []
    names = await group_user_names(ev.group_id)
    return [FriendRow(user_id=friend_id, name=names.get(friend_id, friend_id)) for friend_id in friend_ids]


def _target_of(ev: Event) -> str:
    return ev.at if ev.at else ev.text.strip()


@sv_friend.on_command(
    ("添加🦌友", "添加鹿友"),
    to_ai="""把某人添加为自己的🦌友，之后 TA 可以帮自己签到。
    当用户说“加个🦌友”“把 TA 加进我的🦌友”并 @ 对方时调用。

    Args:
        text: 对方账号；也可由用户 @ 对方，二者取其一
    """,
    covers=["🦌友", "添加好友"],
    aliases=["🦌管·添加🦌友"],
)
async def add_deer_friend(bot: Bot, ev: Event) -> None:
    target_id = _target_of(ev)
    if not target_id.isdigit():
        ai_return("没有识别到账号：需要 @ 对方或提供对方账号。")
        return await bot.send("无法获取到🦌友信息，请 @ 对方或直接发送对方账号，例如：添加🦌友 123456789")
    if target_id == ev.user_id:
        ai_return("不能把自己添加为🦌友。")
        return await bot.send("不能把自己添加为🦌友哦~")

    names = await group_user_names(ev.group_id)
    target_name = names.get(target_id, target_id)
    if not await DeerPipeFriend.add_friend(ev.user_id, ev.bot_id, target_id):
        ai_return(f"{target_name} 已经是用户的🦌友了，无需重复添加。")
        return await bot.send("🦌友已存在，无须添加!")

    rows = await _friend_rows(ev, ev.user_id)
    ai_return(f"已把 {target_name} 加为🦌友，当前共 {len(rows)} 位🦌友。")
    img = await render_friends(rows, sender_name(ev))
    await bot.send([f"{sender_name(ev)}成功交到🦌友：{target_name}", MessageSegment.image(img)])


@sv_friend.on_command(
    ("绝交🦌友", "绝交鹿友"),
    to_ai="""把某人从自己的🦌友列表里移除。
    当用户说“删掉这个🦌友”“跟 TA 绝交🦌友”并 @ 对方时调用。

    Args:
        text: 对方账号；也可由用户 @ 对方，二者取其一
    """,
    covers=["🦌友", "删除好友", "绝交"],
    aliases=["🦌管·绝交🦌友"],
)
async def del_deer_friend(bot: Bot, ev: Event) -> None:
    target_id = _target_of(ev)
    if not target_id.isdigit():
        ai_return("没有识别到账号：需要 @ 对方或提供对方账号。")
        return await bot.send("无法获取到🦌友信息，请 @ 对方或直接发送对方账号，例如：绝交🦌友 123456789")

    names = await group_user_names(ev.group_id)
    target_name = names.get(target_id, target_id)
    if not await DeerPipeFriend.remove_friend(ev.user_id, ev.bot_id, target_id):
        ai_return(f"{target_name} 本来就不在用户的🦌友列表里。")
        return await bot.send("🦌友不存在，无须绝交!")

    rows = await _friend_rows(ev, ev.user_id)
    ai_return(f"已和 {target_name} 绝交，当前还剩 {len(rows)} 位🦌友。")
    if not rows:
        return await bot.send(f"{sender_name(ev)}成功绝交🦌友：{target_name}\n现在没有🦌友了~")
    img = await render_friends(rows, sender_name(ev))
    await bot.send([f"{sender_name(ev)}成功绝交🦌友：{target_name}", MessageSegment.image(img)])


@sv_friend.on_fullmatch(
    ("我的🦌友", "我的鹿友"),
    to_ai="""查看自己的🦌友列表（图片）。
    当用户问“我有哪些🦌友”“我的好友列表”时调用。

    Args:
        text: 无需参数，留空即可
    """,
    covers=["🦌友", "好友列表"],
    aliases=["🦌管·我的🦌友"],
)
async def my_deer_friends(bot: Bot, ev: Event) -> None:
    rows = await _friend_rows(ev, ev.user_id)
    if not rows:
        ai_return("用户还没有🦌友。")
        return await bot.send("你还没有🦌友呢！")

    ai_return("🦌友列表：" + "、".join(row.name for row in rows))
    img = await render_friends(rows, sender_name(ev))
    await bot.send(MessageSegment.image(img))
