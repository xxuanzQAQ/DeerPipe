"""🦌管帮助。"""

import json
from pathlib import Path

import aiofiles
from PIL import Image

from gsuid_core.bot import Bot
from gsuid_core.help.draw_new_plugin_help import get_new_help
from gsuid_core.help.model import PluginHelp
from gsuid_core.help.utils import register_help
from gsuid_core.models import Event
from gsuid_core.sv import SV, get_plugin_available_prefix

from ..utils.resource import ICON_PATH
from ..version import DeerPipe_version

HELP_DATA = Path(__file__).parent / "help.json"

sv_help = SV("🦌管帮助")


async def _load_help() -> dict[str, PluginHelp]:
    async with aiofiles.open(HELP_DATA, "rb") as file:
        return json.loads(await file.read())


async def _get_help() -> bytes:
    return await get_new_help(
        plugin_name="DeerPipe",
        plugin_info={f"v{DeerPipe_version}": ""},
        plugin_icon=Image.open(ICON_PATH),
        plugin_help=await _load_help(),
        plugin_prefix=get_plugin_available_prefix("DeerPipe"),
        banner_sub_text="每月都要好好记录！",
        enable_cache=True,
    )


@sv_help.on_fullmatch(("🦌帮助", "鹿帮助"), block=True)
async def deer_help(bot: Bot, ev: Event) -> None:
    await bot.send(await _get_help())


register_help(
    "DeerPipe",
    f"{get_plugin_available_prefix('DeerPipe')}🦌帮助",
    Image.open(ICON_PATH),
)
