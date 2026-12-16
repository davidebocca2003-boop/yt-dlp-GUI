import hashlib
import os
import platform
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from urllib.request import urlopen


from core import app_data_dir, load_preferences
from i18n import set_language, translate as _


BIN = app_data_dir() / "bin"


def fetch(url, limit):
    with urlopen(url, timeout=20) as response:
        content = response.read(limit + 1)
    if len(content) > limit:
        raise ValueError(_("The downloaded file is too large."))
    return content


def verified_asset(release, asset, checksum_file, limit):
    lines = fetch(f"{release}/{checksum_file}", 65536).decode("ascii").splitlines()
    for line in lines:
        fields = line.split()
        if fields and (
            fields[1:] in ([asset], [f"*{asset}"])
            or checksum_file == f"{asset}.sha256sum" and len(fields) == 1
        ):
            expected = fields[0].lower()
            break
    else:
        raise ValueError(_("Checksum missing for {asset}.", asset=asset))
    if not re.fullmatch(r"[a-f0-9]{64}", expected):
        raise ValueError(_("Invalid checksum for {asset}.", asset=asset))
    content = fetch(f"{release}/{asset}", limit)
    if hashlib.sha256(content).hexdigest() != expected:
        raise ValueError(_("SHA-256 verification failed for {asset}.", asset=asset))
    return content


def update():
    BIN.mkdir(mode=0o755, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=BIN) as temporary:
        staging = Path(temporary)
        downloader = staging / "yt-dlp"
        downloader.write_bytes(verified_asset(
            "https://github.com/yt-dlp/yt-dlp/releases/latest/download",
            "yt-dlp", "SHA2-256SUMS", 32 * 1024 * 1024,
        ))
        downloader.chmod(0o755)
        yt_dlp_version = subprocess.check_output(
            [str(downloader), "--ignore-config", "--version"], text=True, timeout=15
        ).strip()

        arch = platform.machine()
        if arch not in {"x86_64", "aarch64"}:
            raise ValueError(_("Automatic Deno updates do not support {arch}.", arch=arch))
        asset = f"deno-{arch}-unknown-linux-gnu.zip"
        archive = staging / asset
        archive.write_bytes(verified_asset(
            "https://github.com/denoland/deno/releases/latest/download",
            asset, f"{asset}.sha256sum", 150 * 1024 * 1024,
        ))
        deno = staging / "deno"
        with zipfile.ZipFile(archive) as release:
            with release.open("deno") as source, deno.open("wb") as target:
                shutil.copyfileobj(source, target)
        deno.chmod(0o755)
        subprocess.run([str(deno), "--version"], check=True, stdout=subprocess.DEVNULL, timeout=15)
        deno.replace(BIN / "deno")
        downloader.replace(BIN / "yt-dlp")
    print(_("yt-dlp {version} and Deno are ready. Select Analyze to try again.", version=yt_dlp_version))


if __name__ == "__main__":
    set_language(os.environ.get("GUI_DLP_LANGUAGE") or load_preferences().get("language"))
    try:
        update()
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.SubprocessError) as error:
        raise SystemExit(_("Downloader update failed: {error}", error=error)) from None
