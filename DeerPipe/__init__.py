"""🦌管签到 · GsCore 移植版。"""

from gsuid_core.sv import Plugins

# 原版命令就是 emoji 本身，不带前缀才符合用户习惯
Plugins(
    name="DeerPipe",
    force_prefix=[],
    disable_force_prefix=True,
    allow_empty_prefix=True,
)
