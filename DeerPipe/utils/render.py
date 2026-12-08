"""签到面板 / 排行榜 / 🦌友列表的 PIL 渲染。"""

from dataclasses import dataclass
from datetime import date
from typing import Sequence

from PIL import Image, ImageDraw

from gsuid_core.pool import to_thread
from gsuid_core.utils.fonts.fonts import core_font
from gsuid_core.utils.image.convert import convert_img

from .resource import CHECK_IMG, DEERPIPE_IMG

IMG_W = 700
BOX_W = 100
BOX_H = 100

RED = (231, 76, 60)
ORANGE = (230, 126, 34)
GREEN = (46, 204, 113)
GRAY = (127, 140, 141)
DARK = (44, 62, 80)
CARD_BG = (240, 244, 248)
FRIEND_BG = (232, 243, 232)


@dataclass(frozen=True)
class RankRow:
    order: int
    name: str
    count: int


@dataclass(frozen=True)
class FriendRow:
    user_id: str
    name: str


def _short(text: str, limit: int) -> str:
    return text if len(text) <= limit else f"{text[: limit - 1]}…"


def _month_calendar(now: date) -> list[list[int | None]]:
    """周一开头的月历，每行 7 格；与 Yunzai 原版布局一致。"""
    first = date(now.year, now.month, 1)
    days_in_month = (date(now.year + now.month // 12, now.month % 12 + 1, 1) - first).days
    first_weekday = first.weekday()

    weeks: list[list[int | None]] = []
    week: list[int | None] = [None] * 7
    day = 1
    for index in range(first_weekday, 7):
        week[index] = day
        day += 1
    weeks.append(week)
    while day <= days_in_month:
        week = [None] * 7
        for index in range(7):
            if day > days_in_month:
                break
            week[index] = day
            day += 1
        weeks.append(week)
    return weeks


@to_thread
def _panel_sync(now: date, name: str, counts: dict[int, int]) -> Image.Image:
    calendar_rows = _month_calendar(now)
    img_h = BOX_H * (len(calendar_rows) + 1)
    img = Image.new("RGB", (IMG_W, img_h), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    draw.text((12, 10), f"{now.year}-{now.month:02d} 签到", font=core_font(30), fill=(0, 0, 0))
    draw.text((12, 52), _short(name, 20), font=core_font(26, 500), fill=(90, 90, 90))

    deer = Image.open(DEERPIPE_IMG).convert("RGBA")
    check = Image.open(CHECK_IMG).convert("RGBA")
    count_font = core_font(22, 700)
    day_font = core_font(26)

    for week_index, week in enumerate(calendar_rows):
        for day_index, day in enumerate(week):
            if day is None:
                continue
            x0 = day_index * BOX_W
            y0 = (week_index + 1) * BOX_H
            img.paste(deer, (x0, y0), deer)

            count = counts.get(day, 0)
            if count > 0:
                img.paste(check, (x0, y0), check)

            draw.text((x0 + 6, y0 + BOX_H - 8), str(day), font=day_font, fill=(70, 70, 70), anchor="ls")
            if count > 1:
                text = "x99+" if count > 99 else f"x{count}"
                draw.text(
                    (x0 + BOX_W - 6, y0 + BOX_H - 8),
                    text,
                    font=count_font,
                    fill=RED,
                    anchor="rs",
                    stroke_width=2,
                    stroke_fill=(255, 255, 255),
                )
    return img


@to_thread
def _rank_sync(rows: Sequence[RankRow], month: int, title: str) -> Image.Image:
    width = 560
    header_h = 110
    row_h = 58
    footer_h = 24
    body_h = len(rows) * row_h if rows else 96
    height = header_h + body_h + footer_h

    img = Image.new("RGB", (width, height), CARD_BG)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((16, 16, width - 16, height - 16), radius=18, fill=(255, 255, 255))
    draw.text(
        (width // 2, 58),
        f"{month} 月{title}排行榜",
        font=core_font(34),
        fill=DARK,
        anchor="mm",
    )

    if not rows:
        draw.text((width // 2, header_h + 44), "本月还没有人上榜", font=core_font(26), fill=GRAY, anchor="mm")
        return img

    name_font = core_font(28)
    order_font = core_font(28, 700)
    count_font = core_font(28, 700)
    colors = {1: RED, 2: ORANGE, 3: GREEN}
    for index, row in enumerate(rows):
        center_y = header_h + index * row_h + row_h // 2
        draw.text(
            (56, center_y),
            str(row.order),
            font=order_font,
            fill=colors.get(row.order, GRAY),
            anchor="lm",
        )
        draw.text((100, center_y), _short(row.name, 12), font=name_font, fill=DARK, anchor="lm")
        draw.text((width - 56, center_y), f"{row.count} 次", font=count_font, fill=RED, anchor="rm")
        if index < len(rows) - 1:
            line_y = header_h + (index + 1) * row_h
            draw.line((48, line_y, width - 48, line_y), fill=(236, 240, 241), width=1)
    return img


@to_thread
def _friends_sync(rows: Sequence[FriendRow], my_name: str) -> Image.Image:
    width = 560
    header_h = 96
    card_w = 250
    card_h = 160
    col_step = 270
    row_step = 176
    columns = 2
    page = list(rows)[:12]
    body_rows = (len(page) + columns - 1) // columns if page else 1
    height = header_h + body_rows * row_step + 12

    img = Image.new("RGB", (width, height), FRIEND_BG)
    draw = ImageDraw.Draw(img)
    draw.text(
        (width // 2, 50),
        f"{_short(my_name, 14)} 的鹿友",
        font=core_font(34),
        fill=DARK,
        anchor="mm",
    )

    if not page:
        draw.text((width // 2, header_h + 70), "还没有鹿友，先添加一个吧", font=core_font(26), fill=GRAY, anchor="mm")
        return img

    deer = Image.open(DEERPIPE_IMG).convert("RGBA").resize((88, 72), Image.Resampling.LANCZOS)
    name_font = core_font(24, 700)
    id_font = core_font(16)
    for index, row in enumerate(page):
        col = index % columns
        line = index // columns
        x0 = 20 + col * col_step
        y0 = header_h + line * row_step
        draw.rounded_rectangle((x0, y0, x0 + card_w, y0 + card_h), radius=14, fill=(255, 255, 255))
        img.paste(deer, (x0 + (card_w - 88) // 2, y0 + 14), deer)
        draw.text((x0 + card_w // 2, y0 + 112), _short(row.name, 10), font=name_font, fill=(74, 103, 65), anchor="mm")
        draw.text((x0 + card_w // 2, y0 + 138), f"ID {_short(row.user_id, 12)}", font=id_font, fill=GRAY, anchor="mm")
    return img


async def render_panel(now: date, name: str, counts: dict[int, int]) -> bytes:
    img = await _panel_sync(now, name, counts)
    return await convert_img(img)


async def render_rank(rows: Sequence[RankRow], month: int, title: str) -> bytes:
    img = await _rank_sync(rows, month, title)
    return await convert_img(img)


async def render_friends(rows: Sequence[FriendRow], my_name: str) -> bytes:
    img = await _friends_sync(rows, my_name)
    return await convert_img(img)
