---
updated: 2026-11-30
---

# DeerPipe · 每月🦌管签到（GsCore 版）

_✨ 每月签到 · 月历面板 · 群排行榜 · 🦌友互帮 ✨_

移植自 Yunzai 插件 [yunzai-plugin-deer-pipe](https://github.com/zhiyu1998/yunzai-plugin-deer-pipe)，
算法与文案沿用上游 [nonebot-plugin-deer-pipe](https://github.com/SamuNatsu/nonebot-plugin-deer-pipe)。

## 📖 介绍

GsCore 版的🦌管签到小插件：每天发一个 🦌 就记一次，按月生成签到月历，能补签、能戒除、
能看本群排行榜，还能加🦌友互帮。所有图都用 Pillow 现场画，不需要 Redis、sharp 或浏览器。

## 📦 命令合集

无前缀，直接发送：

```shell
🦌                  # 今天签到一次（也可以用“鹿”）
看🦌                # 看自己的本月面板
看🦌 @某人           # 看别人的本月面板
补🦌 3              # 补签本月 3 号（只能补没🦌过的日子）
戒🦌                # 抵消今天的一次
戒🦌 3              # 把本月 3 号清零
🦌榜                # 本群本月次数排行榜
戒🦌榜               # 本群本月次数最少的排行
添加🦌友 @某人        # 把对方加为自己的🦌友
绝交🦌友 @某人        # 移除🦌友
我的🦌友             # 看自己的🦌友列表
帮🦌 @某人           # 替🦌友签到一次
🦌帮助              # 插件帮助图
```

> `帮🦌` 前提：先用 `添加🦌友` 把对方加进自己的🦌友列表，否则会提示「ta 不是你的🦌友哦」。

## 🗂️ 数据

- 表：`deerpipesign`（一人一天一行，记录次数）、`deerpipefriend`（🦌友关系）——存在 Core 的 `data/GsData.db`。
- 按自然月统计，跨月自动重新开始，无需手动重置。
- 排行榜只统计本群成员（Core 的 `CoreUser` 里见过的、在本群说过话的人）。
- 从 Yunzai 版迁移过来的历史 Redis 数据不会自动同步。

## 🤖 AI 集成

- 命令层带 `to_ai`：AI 可以直接调用签到、看面板、补签、戒除、榜单、🦌友等命令，并通过 `ai_return` 拿到文字摘要。
- `DeerPipe/ai_knowledge/` 注册了两条知识库条目（插件总览 + 移植差异），启动时随 RAG 同步，AI 因此知道插件存在、命令写法与规则。

## 🔧 目录结构

```
DeerPipe/
├── __init__.py
├── __nest__.py
├── ICON.png
├── pyproject.toml
├── ruff.toml
└── DeerPipe/
    ├── __init__.py          # Plugins(...)
    ├── __full__.py
    ├── version.py
    ├── ai_knowledge/        # AI 知识库注册
    ├── deerpipe_sign/       # 签到 / 补签 / 戒除 / 看面板 / 帮🦌
    ├── deerpipe_rank/       # 🦌榜
    ├── deerpipe_friend/     # 🦌友管理
    ├── deerpipe_help/       # 帮助 + help.json
    ├── texture2d/           # deerpipe.png / check.png
    └── utils/
        ├── database/        # SQLModel 表
        ├── helpers.py
        ├── members.py
        ├── render.py        # Pillow 渲染
        └── resource.py
```

## 🚀 声明

素材来自上游仓库，仅供交流学习使用；严禁用于商业用途。
