"""Run yt-dlp, using Firefox to resolve a stream when page extraction fails."""

import hashlib
import json
import re
import shutil
import signal
import subprocess
import sys
from collections import deque
from pathlib import Path
from urllib.parse import urlsplit

from core import is_web_url


def fallback_allowed(errors):
    message = errors.lower()
    if any(word in message for word in (
        "drm", "sign in", "login required", "authentication required", "http error 401",
        "http error 403", "requested format is not available", "private video", "geo restricted",
    )):
        return False
    return any(word in message for word in (
        "unsupported url", "no video found", "no video could be found",
        "no video formats found", "unable to extract",
    ))


def run_downloader(command, *, analyze, stream_url=None):
    if analyze:
        result = subprocess.run(
            command, input=stream_url + "\n" if stream_url else None,
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        return result.returncode, result.stdout, result.stderr

    errors = deque(maxlen=50)
    started = False
    with subprocess.Popen(
        command, stdin=subprocess.PIPE if stream_url else None, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
    ) as process:
        if stream_url:
            try:
                process.stdin.write(stream_url + "\n")
                process.stdin.close()
            except BrokenPipeError:
                pass
        for line in process.stdout:
            if line.startswith("PROGRESS "):
                started = True
                print(line, end="", flush=True)
            elif line.startswith("ERROR:") or line.startswith("WARNING:"):
                errors.append(line)
            elif not stream_url:
                started |= line.startswith(("[download] Destination:", "[Merger]", "[ExtractAudio]"))
                print(line, end="", flush=True)
        return process.wait(), "started" if started else "", "".join(errors)


def discover_streams(page):
    node = shutil.which("node") or shutil.which("nodejs")
    firefox = shutil.which("firefox") or shutil.which("firefox-esr")
    if not node or not firefox:
        return None
    try:
        process = subprocess.run(
            [node, Path(__file__).with_name("stream_capture.js")],
            input=json.dumps({"url": page, "firefox": firefox}), capture_output=True,
            text=True, encoding="utf-8", errors="replace", timeout=45,
        )
        return json.loads(process.stdout) if process.returncode == 0 else None
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def player_headers(stream):
    headers = stream.get("headers")
    if not isinstance(headers, dict):
        return []
    args = []
    for name in ("User-Agent", "Referer", "Origin"):
        value = headers.get(name)
        if not isinstance(value, str) or not re.fullmatch(r"[ -~]{1,512}", value):
            continue
        if name != "User-Agent" and (name, value) != ("Origin", "null"):
            if not is_web_url(value):
                continue
            url = urlsplit(value)
            if url.path not in ("", "/") or url.query or url.fragment:
                continue
        args.extend(("--add-headers", f"{name}:{value}"))
    return args


def stream_command(command, page, title, stream):
    base = []
    options = iter(command[:-2])
    for option in options:
        if option in ("--cookies-from-browser", "--playlist-items"):
            next(options, None)
        elif option not in ("--no-playlist", "--yes-playlist", "--write-info-json"):
            base.append(option)
    return base + player_headers(stream) + [
        "--no-playlist", "--abort-on-unavailable-fragments", "--batch-file", "-",
        "--replace-in-metadata", "title", r"(?s)^.*$", title,
        "--replace-in-metadata", "id", r"(?s)^.*$", hashlib.sha256(page.encode()).hexdigest()[:12],
    ]


def clean_analysis(output, title, thumbnail):
    try:
        info = json.loads(output)
        formats = info["formats"]
    except (KeyError, TypeError, ValueError):
        return ""
    if not isinstance(formats, list) or not formats:
        return ""
    fields = ("height", "acodec", "vcodec", "ext", "protocol", "has_drm")
    entry = {
        "title": title,
        "formats": [{key: fmt.get(key) for key in fields} for fmt in formats if isinstance(fmt, dict)],
    }
    if is_web_url(thumbnail) and not urlsplit(thumbnail).query:
        entry["thumbnail"] = thumbnail
    return json.dumps(entry)


def resolve_download(command):
    analyze = "--dump-single-json" in command
    code, output, errors = run_downloader(command, analyze=analyze)
    if command[-2:-1] != ["--"]:
        return code, output, errors
    page = command[-1]
    if not is_web_url(page) or not fallback_allowed(errors):
        return code, output, errors
    if (analyze and output.strip() not in ("", "null")) or (not analyze and (code == 0 or output)):
        return code, output, errors

    capture = discover_streams(page)
    if not isinstance(capture, dict) or not capture.get("streams"):
        return code, output, errors
    title = capture.get("title")
    cleaned = re.sub(r"[^\w .()-]+", " ", title[:200]) if isinstance(title, str) else ""
    title = " ".join(cleaned.split()) or urlsplit(page).hostname
    for stream in capture["streams"]:
        if not isinstance(stream, dict) or not is_web_url(stream.get("url")):
            continue
        args = stream_command(command, page, title, stream)
        result, media, detail = run_downloader(args, analyze=analyze, stream_url=stream["url"])
        if result == 0:
            if not analyze:
                return 0, "", ""
            if info := clean_analysis(media, title, capture.get("thumbnail")):
                return 0, info, ""
        if not analyze and media:
            # Once downloading starts, keep a partial file available for retry.
            break
        if "drm" in detail.lower():
            return 1, "", "ERROR: The stream detected by Firefox is DRM-protected.\n"
    return 1, "", "ERROR: Could not download a playable stream detected by Firefox.\n"


if __name__ == "__main__":
    def interrupted(signum, _frame):
        raise SystemExit(128 + signum)

    signal.signal(signal.SIGTERM, interrupted)
    code, output, errors = resolve_download(sys.argv[1:])
    if "--dump-single-json" in sys.argv:
        sys.stdout.write(output)
    sys.stderr.write(errors)
    raise SystemExit(code)
