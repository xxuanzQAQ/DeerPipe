"""插件内资源路径。"""

from pathlib import Path

PACKAGE_PATH = Path(__file__).resolve().parent.parent
PLUGIN_PATH = PACKAGE_PATH.parent

TEXTURE_PATH = PACKAGE_PATH / "texture2d"
DEERPIPE_IMG = TEXTURE_PATH / "deerpipe.png"
CHECK_IMG = TEXTURE_PATH / "check.png"
ICON_PATH = PLUGIN_PATH / "ICON.png"
