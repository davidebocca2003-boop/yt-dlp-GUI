import json
import os
import re
import tempfile
from pathlib import Path
from urllib.parse import urlsplit


APP_ID = "yt-dlp-gui"


def user_directory(variable, default):
    path = Path(os.environ.get(variable, ""))
    return path if path.is_absolute() else Path.home() / default


def app_data_dir():
    return user_directory("XDG_DATA_HOME", ".local/share") / APP_ID


def preferences_file():
    return user_directory("XDG_CONFIG_HOME", ".config") / APP_ID / "preferences.json"


def load_preferences():
    try:
        values = json.loads(preferences_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(values, dict):
        return {}
    preferences = {}
    folder = values.get("folder")
    if isinstance(folder, str) and Path(folder).is_absolute() and Path(folder).is_dir():
        preferences["folder"] = folder
    if values.get("mode") in ("video", "audio"):
        preferences["mode"] = values["mode"]
    return preferences


def save_preferences(folder, mode):
    path = preferences_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
        try:
            json.dump({"folder": folder, "mode": mode}, handle)
            handle.close()
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)


def is_web_url(value):
    try:
        parts = urlsplit(value)
        return parts.scheme in ("https", "http") and bool(parts.hostname)
    except ValueError:
        return False


def available_formats(entry, mode, can_merge):
    formats = entry.get("formats") if "formats" in entry else [entry]
    media = [item for item in (formats or []) if item.get("protocol") != "mhtml"
             and not item.get("has_drm")]
    audio = [item for item in media if item.get("acodec") != "none" and item.get("vcodec") == "none"]
    combined = [item for item in media if item.get("acodec") != "none" and item.get("vcodec") != "none"]
    if mode == "audio":
        extensions = {item["ext"] for item in audio if re.fullmatch(r"[a-z0-9]+", item.get("ext") or "")}
        return bool(audio or (can_merge and combined)), extensions
    video = combined
    if can_merge and audio:
        video = video + [item for item in media if item.get("vcodec") != "none" and item.get("acodec") == "none"]
    return bool(video), {item["height"] for item in video if type(item.get("height")) is int and item["height"] > 0}


def format_choices(entries, mode, can_merge):
    """Offer an explicit quality only when every checked item provides it."""
    availability = [available_formats(entry, mode, can_merge) for entry in entries]
    if not availability or not all(usable for usable, _ in availability):
        return {}
    common = set.intersection(*(values for _, values in availability))
    if mode == "video":
        choices = {"best": ("Migliore per ogni video", best_format_args(mode, can_merge))}
        for height in sorted(common, reverse=True):
            limit = f"[height={height}]"
            selector = f"bv{limit}+ba/b{limit}" if can_merge else f"b{limit}"
            choices[str(height)] = (f"{height}p", ["-f", selector])
        return choices
    choices = {"best": ("Migliore per ogni elemento", best_format_args(mode, can_merge))}
    for extension in sorted(common):
        choices[extension] = (f"{extension.upper()} originale", ["-f", f"ba[ext={extension}]"])
    if can_merge:
        choices["mp3"] = ("MP3", ["-f", "ba/b", "-x", "--audio-format", "mp3"])
    return choices


def failure_message(errors, returncode):
    if any("Failed to resolve" in line or "Name or service not known" in line
           or "Temporary failure in name resolution" in line for line in errors):
        return "Impossibile raggiungere il sito (errore DNS). Controlla la connessione e riprova."
    detail = next(
        (line for line in reversed(errors) if line.startswith("ERROR:")),
        errors[-1] if errors else "",
    )
    return detail[:450] or f"L’operazione è terminata con il codice {returncode}."


def playlist_rows(info):
    if "entries" not in info:
        return [(0, info)]
    return [
        (entry.get("playlist_index") or index, entry)
        for index, entry in enumerate(info["entries"] or [], 1)
        if isinstance(entry, dict)
    ]


def thumbnails(entry):
    options = [entry.get("thumbnail")]
    options.extend(item.get("url") for item in reversed(entry.get("thumbnails") or []))
    if (entry.get("ie_key") == "Youtube" or entry.get("extractor_key") == "Youtube") and re.fullmatch(
        r"[\w-]{11}", entry.get("id") or "", re.ASCII
    ):
        options.append("https://i.ytimg.com/vi/" + entry["id"] + "/hqdefault.jpg")
    return [url for url in dict.fromkeys(options) if url and is_web_url(url)]


def queued_links(text):
    """Read one HTTP(S) link per non-empty line, preserving input order."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    links = [line for line in lines if is_web_url(line) and not any(c.isspace() for c in line)]
    return links, len(lines) - len(links)


def best_format_args(mode, can_merge):
    if mode == "audio":
        return ["-f", "ba/b", "-x"] if can_merge else ["-f", "ba"]
    return ["-f", "bv*+ba/b" if can_merge else "b"]


def download_args(url, folder, mode, quality, format_args, playlist_option, selected=()):
    if mode == "audio":
        suffix = " [audio]"
    else:
        suffix = f" [{quality}p]" if quality != "best" else ""
    args = [
        playlist_option, "--newline", "--no-overwrites",
        "--progress-template", "download:PROGRESS %(progress._percent_str)s",
        "-P", folder, "-o", f"%(title).170B [%(id)s]{suffix}.%(ext)s",
        *format_args,
    ]
    if playlist_option == "--yes-playlist":
        args.append("--no-abort-on-error")
    if selected and selected[0]:
        args.extend(["--playlist-items", ",".join(map(str, selected))])
    return args + ["--", url]
