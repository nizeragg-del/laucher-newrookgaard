import os
import sys
import json
import tempfile
import subprocess
from pathlib import Path
from packaging.version import Version

import requests
from PyQt6.QtCore import QThread, pyqtSignal


GITHUB_REPO = "nizeragg-del/client-newrookgaard"
LAUNCHER_VERSION = "1.0.0"
LAUNCHER_ASSET_NAME = "NewRookgaard-Launcher.exe"
CLIENT_INSTALLER_NAME = "NewRookgaard-Client-Setup.exe"


def get_launcher_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).parent.parent


def get_install_dir():
    return Path(os.getenv("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "New Rookgaard Client"


class UpdateCheckWorker(QThread):
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)

    def run(self):
        try:
            url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
            resp = requests.get(url, timeout=5, headers={"Accept": "application/vnd.github.v3+json"})
            resp.raise_for_status()
            self.finished.emit(resp.json())
        except Exception as e:
            self.error.emit(str(e))


class DownloadWorker(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, url, dest_path, parent=None):
        super().__init__(parent)
        self.url = url
        self.dest_path = dest_path

    def run(self):
        try:
            resp = requests.get(self.url, stream=True, timeout=60)
            resp.raise_for_status()
            total = int(resp.headers.get("content-length", 0))
            downloaded = 0
            with open(self.dest_path, "wb") as f:
                for chunk in resp.iter_content(chunk_size=65536):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total > 0:
                            self.progress.emit(int(downloaded * 100 / total))
            self.finished.emit(self.dest_path)
        except Exception as e:
            self.error.emit(str(e))


def fetch_latest_installer_url():
    try:
        url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
        resp = requests.get(url, timeout=5, headers={"Accept": "application/vnd.github.v3+json"})
        resp.raise_for_status()
        _, _, installer_url = parse_release_data(resp.json())
        return installer_url
    except Exception:
        return None


def parse_release_data(data):
    tag = data.get("tag_name", "0.0.0").lstrip("v")
    launcher_asset = None
    installer_asset = None
    for asset in data.get("assets", []):
        name = asset.get("name", "")
        if name == LAUNCHER_ASSET_NAME:
            launcher_asset = asset.get("browser_download_url")
        elif name == CLIENT_INSTALLER_NAME:
            installer_asset = asset.get("browser_download_url")
    return tag, launcher_asset, installer_asset


def is_newer_version(latest_tag):
    try:
        return Version(latest_tag) > Version(LAUNCHER_VERSION.lstrip("v"))
    except Exception:
        return False


def perform_self_update(new_exe_path):
    launcher_dir = get_launcher_dir()
    current_exe = launcher_dir / "NewRookgaard-Launcher.exe"
    batch_path = launcher_dir / "_update.bat"

    batch_content = f"""@echo off
chcp 65001 >nul
title Atualizando Launcher...
echo Aguarde, atualizando o launcher...
timeout /t 2 /nobreak >nul
:retry
del /f /q "{current_exe}" 2>nul
if exist "{current_exe}" goto retry
copy /y "{new_exe_path}" "{current_exe}" >nul
start "" "{current_exe}"
del /f /q "{batch_path}" 2>nul
del /f /q "{new_exe_path}" 2>nul
"""
    with open(batch_path, "w", encoding="ascii") as f:
        f.write(batch_content)

    subprocess.Popen(
        ["cmd.exe", "/c", str(batch_path)],
        shell=True,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    sys.exit(0)
