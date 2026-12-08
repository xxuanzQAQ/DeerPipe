"""群成员昵称查询：榜单与🦌友展示都用 CoreUser 里见过的群成员。"""

from gsuid_core.utils.database.models import CoreUser


async def group_user_names(group_id: str | None) -> dict[str, str]:
    if not group_id:
        return {}
    rows = await CoreUser.get_group_all_user(group_id)
    if rows is None:
        return {}
    names: dict[str, str] = {}
    for row in rows:
        if not isinstance(row, CoreUser):
            continue
        user_id = row.user_id
        name = row.user_name
        if not isinstance(user_id, str) or not user_id:
            continue
        if not isinstance(name, str) or not name or name == "1":
            continue
        names[user_id] = name
    return names
