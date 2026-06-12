import sys
from pathlib import Path

from PyQt6.QtGui import QIcon, QPixmap


def resource_root():
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


def asset_path(*parts):
    return resource_root().joinpath("assets", "ui", *parts)


def pixmap(*parts):
    return QPixmap(str(asset_path(*parts)))


def icon(*parts):
    return QIcon(str(asset_path(*parts)))
