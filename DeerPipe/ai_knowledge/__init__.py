"""DeerPipe 的 AI 知识库：插件加载时注册，供 RAG 检索。"""

from gsuid_core.ai_core.configs.ai_config import ai_config

if ai_config.get_config("enable").data:
    from gsuid_core.ai_core.models import KnowledgePoint
    from gsuid_core.ai_core.register import ai_entity

    _PLUGIN = "DeerPipe"

    def _kp(kp_id: str, title: str, content: str, tags: list[str]) -> None:
        ai_entity(
            KnowledgePoint(
                id=kp_id,
                plugin=_PLUGIN,
                title=title,
                content=content,
                tags=tags,
            )
        )

    def register_knowledge() -> None:
        _kp(
            "deerpipe_overview",
            "DeerPipe · 每月🦌管签到与排行榜",
            """# DeerPipe · 每月🦌管签到

DeerPipe 是 GsCore 版的「🦌管签到」插件，移植自 Yunzai / NoneBot 的同名插件。
插件没有前缀，命令就是 emoji 本身，直接照抄发送即可。

## 命令
- `🦌` 或 `鹿`：今天签到一次，返回本月签到的月历面板图。
- `看🦌`：查看自己的面板；`看🦌` + @某人 查看对方。
- `补🦌 3`：补签本月 3 号（只能补还没🦌过的日子）。
- `戒🦌`：抵消今天的一次；`戒🦌 3` 把本月 3 号清零。
- `🦌榜` / `戒🦌榜`：本群本月次数最多 / 最少的排行榜（仅群聊可用）。
- `添加🦌友 @某人`、`绝交🦌友 @某人`、`我的🦌友`：维护🦌友。
- `帮🦌 @某人`：替🦌友签到一次，前提是对方已把你加为🦌友。
- `🦌帮助`：插件帮助图。

## 规则
- 数据按自然月统计，跨月自动重新开始，不需要手动清零。
- 一天可以多次签到，面板上用 `xN` 标出；补签把该天记为 1 次，已经🦌过的日子不能补。
- 戒🦌是抵消：当天有记录才减 1，历史日期直接清零。
- 排行榜只统计本群成员（CoreUser 里见过的、在本群发过言的人），私聊里不提供榜单。
- 🦌友是单向关系：A 把 B 加为🦌友后，A 才能用 `帮🦌 @B` 替 B 签到；B 要帮 A 得由 B 自己添加 A。

## 存储
- 签到与🦌友数据存在 GsCore 数据库的 `deerpipesign` / `deerpipefriend` 表（data/GsData.db），不走 Redis。
- 迁移自 Yunzai 版时，原 Redis 里的历史记录不会自动带过来，属于全新开始。

## 出错了怎么办
- 「无法获取到🦌友信息」：没有 @ 对方，也没有给出数字账号。
- 「ta 不是你的🦌友哦」：还没把对方加进自己的🦌友列表，先发 `添加🦌友` + @对方。
- 榜单为空：本月没人签过，或群里成员还没被 CoreUser 记录到。""",
            [
                "DeerPipe",
                "🦌管",
                "鹿管",
                "签到",
                "月历",
                "补签",
                "戒🦌",
                "排行榜",
                "🦌友",
                "帮🦌",
            ],
        )
        _kp(
            "deerpipe_migration",
            "DeerPipe · 从 Yunzai 移植的差异",
            """# DeerPipe 移植差异（Yunzai → GsCore）

## 架构
- 触发器用 `SV` / `Plugins`：插件名 `DeerPipe`，无前缀、允许空前缀，命令保持 `🦌`、`看🦌`、`🦌榜` 原样。
- 数据层从 Redis 换成 SQLModel：`deerpipesign`（user_id + bot_id + sign_date + count）与
  `deerpipefriend`（user_id + bot_id + friend_id）。
- 渲染从 sharp + puppeteer 换成 Pillow：月历、排行榜、🦌友列表都由 `utils/render.py` 画，不再需要浏览器。
- 原版的「lastSignMonth 换月清空」逻辑删除，改为按 sign_date 前缀直接过滤自然月。

## 行为差异
- `戒🦌榜` 在原版按次数升序；这里同样是升序，且只列出本月有记录的人。
- 补🦌 只会把空白日子补成 1，不会把已经🦌过的日子改成更小的数（原版会静默覆盖，属于 bug）。
- 未登录 / 私聊场景：榜单要求群聊；🦌友列表在私聊里也能看，只是显示账号而不是群昵称。
- AI 集成：命令层带 `to_ai`，AI 可直接调用签到、看面板、补签、戒除、榜单和🦌友命令。

## 给部署者
- 依赖只用 Pillow（Core 已内置），无需 Redis、sharp、puppeteer。
- 插件目录：`plugins/DeerPipe/`，资源在 `DeerPipe/texture2d/`（deerpipe.png、check.png）。
- 帮助图走 Core 的 `get_new_help`，命令是 `🦌帮助`，同时注册到全局插件帮助一览。""",
            [
                "DeerPipe",
                "移植",
                "Yunzai",
                "GsCore",
                "SQLModel",
                "Pillow",
                "to_ai",
                "知识库",
            ],
        )

    register_knowledge()
