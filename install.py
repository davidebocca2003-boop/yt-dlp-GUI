#!/usr/bin/env python3
"""Install the application and its launchers for the current desktop user."""

import argparse
import os
import shutil
import subprocess
from pathlib import Path

from core import APP_ID, app_data_dir, user_directory


SOURCE = Path(__file__).resolve().parent
FILES = ("VERSION", "app.py", "core.py", "update_engine.py", "assets/scarica-video.png")
NAME = "Scarica video"


def desktop_directory():
    try:
        result = subprocess.run(
            ["xdg-user-dir", "DESKTOP"], check=True, text=True, capture_output=True
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return Path.home() / "Desktop"
    return Path(result) if Path(result).is_absolute() else Path.home() / "Desktop"


def desktop_string(value):
    return str(value).replace("\\", "\\\\").replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")


def exec_argument(path):
    value = str(path).replace("%", "%%")
    escaped = "".join("\\" + char if char in '\\"$`' else char for char in value)
    return '"' + desktop_string(escaped) + '"'


def launcher_contents(app_dir):
    script = exec_argument(app_dir / "app.py")
    icon = desktop_string(app_dir / "assets/scarica-video.png")
    return "\n".join((
        "[Desktop Entry]",
        "Type=Application",
        f"Name={NAME}",
        "Comment=Scarica video, playlist e tracce audio con yt-dlp",
        "TryExec=/usr/bin/python3",
        f"Exec=/usr/bin/python3 {script}",
        f"Icon={icon}",
        "Terminal=false",
        "Categories=AudioVideo;",
        "StartupNotify=false",
        "",
    ))


def write_launcher(path, contents, executable=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(contents, encoding="utf-8")
    if executable:
        path.chmod(0o755)
        if shutil.which("gio"):
            subprocess.run(
                ["gio", "set", str(path), "metadata::trusted", "true"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
            )


def install(add_desktop):
    app_dir = app_data_dir()
    data_dir = user_directory("XDG_DATA_HOME", ".local/share")
    for filename in FILES:
        target = app_dir / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.resolve() != (SOURCE / filename).resolve():
            shutil.copyfile(SOURCE / filename, target)

    contents = launcher_contents(app_dir)
    menu = data_dir / "applications" / f"{APP_ID}.desktop"
    write_launcher(menu, contents)
    print(f"Menu: {menu}")
    if add_desktop:
        desktop = desktop_directory()
        if desktop == Path.home():
            print("Cartella Scrivania disattivata. Il collegamento è disponibile nel menu.")
        else:
            shortcut = desktop / f"{NAME}.desktop"
            write_launcher(shortcut, contents, executable=True)
            print(f"Scrivania: {shortcut}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-desktop", action="store_true", help="Crea solo il collegamento nel menu.")
    args = parser.parse_args()
    install(add_desktop=not args.no_desktop)
