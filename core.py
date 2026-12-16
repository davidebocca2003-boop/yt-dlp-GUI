import json
import os
import re
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from i18n import LANGUAGES, translate as _


APP_ID = "yt-dlp-gui"


def user_directory(variable, default):
    path = Path(os.environ.get(variable, ""))
    return path if path.is_absolute() else Path.home() / default


def app_data_dir():
    return user_directory("XDG_DATA_HOME", ".local/share") / APP_ID


def preferences_file():
    return user_directory("XDG_CONFIG_HOME", ".config") / APP_ID / "preferences.json"


def load_preferences():
    values = read_json(preferences_file(), {})
    if not isinstance(values, dict):
        return {}
    preferences = {}
    folder = values.get("folder")
    if isinstance(folder, str) and Path(folder).is_absolute() and Path(folder).is_dir():
        preferences["folder"] = folder
    if values.get("mode") in ("video", "audio"):
        preferences["mode"] = values["mode"]
    if values.get("language") in LANGUAGES:
        preferences["language"] = values["language"]
    return preferences


def save_preferences(folder, mode, language=None):
    values = {"folder": folder, "mode": mode}
    language = language if language in LANGUAGES else load_preferences().get("language")
    if language:
        values["language"] = language
    write_json(preferences_file(), values)


def read_json(path, fallback):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return fallback


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
        try:
            json.dump(data, handle)
            handle.close()
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)


def is_web_url(value):
    if not isinstance(value, str) or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in value):
        return False
    try:
        parts = urlsplit(value)
        port = parts.port
        return (
            parts.scheme in ("https", "http") and bool(parts.hostname)
            and parts.username is None and (port is None or port > 0)
        )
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
        choices = {"best": _("Best for each video")}
        choices.update((str(height), f"{height}p") for height in sorted(common, reverse=True))
        return choices
    choices = {"best": _("Best for each item")}
    choices.update((ext, _("Original {ext}", ext=ext.upper())) for ext in sorted(common))
    if can_merge:
        choices["mp3"] = "MP3"
    return choices


def failure_message(errors, returncode):
    messages = "\n".join(errors).lower()
    if "the stream detected by firefox is drm-protected" in messages:
        return _("The stream detected by Firefox is DRM-protected.")
    if "could not download a playable stream detected by firefox" in messages:
        return _("Could not download a playable stream detected by Firefox.")
    if any(marker in messages for marker in (
        "failed to resolve", "name or service not known", "temporary failure in name resolution",
    )):
        return _("Could not reach the site (DNS error). Check your connection and try again.")
    if "sign in to confirm" in messages or "login required" in messages:
        return _("The site requires verification. Select Update downloader or check the browser session.")
    if ("ffmpeg not found" in messages or "ffmpeg is not installed" in messages
            or "ffprobe and ffmpeg not found" in messages):
        return _("FFmpeg is unavailable. Install FFmpeg or choose an original format.")
    if "requested format is not available" in messages:
        return _("The requested quality or format is unavailable. Analyze the link and choose an available option.")
    if "no space left on device" in messages:
        return _("The destination is full. Free up space or choose another folder.")
    if "unable to open for writing" in messages and "permission denied" in messages:
        return _("The app cannot write to the selected folder. Choose another destination.")
    detail = next(
        (line for line in reversed(errors) if line.startswith("ERROR:")),
        errors[-1] if errors else "",
    )
    return detail[:450] or _("The operation exited with code {returncode}.", returncode=returncode)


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
    links = [line for line in lines if is_web_url(line)]
    return links, len(lines) - len(links)


def download_args(url, folder, mode, quality, format_args, playlist_option, selected=(), *, group_playlist=False):
    if mode == "audio":
        suffix = " [audio]"
    else:
        suffix = f" [{quality}p]" if quality != "best" else ""
    prefix = "%(playlist&Playlist - {:.85}|.).105B/%(playlist_index&{:03d} - |)s" if group_playlist else ""
    args = [
        playlist_option, "--newline", "--no-overwrites",
        "--progress-template", "download:PROGRESS %(progress._percent_str)s",
        "-P", folder, "-o", f"{prefix}%(title).170B [%(id)s]{suffix}.%(ext)s",
        *format_args,
    ]
    if playlist_option == "--yes-playlist":
        args.append("--no-abort-on-error")
    if selected and selected[0]:
        args.extend(["--playlist-items", ",".join(map(str, selected))])
    return args + ["--", url]


def format_args_for(mode, quality, can_merge):
    if mode == "audio":
        if quality == "best":
            return ["-f", "ba/b", "-x"] if can_merge else ["-f", "ba"]
        if quality == "mp3" and can_merge:
            return ["-f", "ba/b", "-x", "--audio-format", "mp3"]
        return ["-f", f"ba[ext={quality}]"]
    if quality == "best":
        return ["-f", "bv*+ba/b" if can_merge else "b"]
    limit = f"[height={quality}]"
    return ["-f", f"bv{limit}+ba/b{limit}" if can_merge else f"b{limit}"]


VIDEO_CONTAINERS = ("mp4", "mkv", "webm")
AUDIO_CONTAINERS = ("mp3", "m4a", "flac", "opus")


@dataclass(frozen=True)
class DownloadOptions:
    playlist_folders: bool = False
    subtitles: str = "none"
    languages: str = "it,en"
    metadata_json: bool = False
    embed_metadata: bool = False
    container: str = "original"

    @classmethod
    def from_record(cls, data):
        if not isinstance(data, dict):
            return cls()
        languages = data.get("languages", "")
        valid_languages = isinstance(languages, str) and re.fullmatch(
            r"[A-Za-z0-9-]+(?:,[A-Za-z0-9-]+)*", languages
        )
        return cls(
            data.get("playlist_folders") is True,
            data["subtitles"] if data.get("subtitles") in ("manual", "auto") and valid_languages else "none",
            languages if valid_languages else "it,en",
            data.get("metadata_json") is True,
            data.get("embed_metadata") is True,
            data["container"] if data.get("container") in VIDEO_CONTAINERS + AUDIO_CONTAINERS else "original",
        )

    def container_for(self, mode):
        supported = AUDIO_CONTAINERS if mode == "audio" else VIDEO_CONTAINERS
        return self.container if self.container in supported else "original"


@dataclass(frozen=True)
class DownloadPreset:
    folder: str
    mode: str
    quality: str
    single_video: bool
    options: DownloadOptions


def valid_quality(mode, quality):
    pattern = r"best|[1-9][0-9]{0,5}" if mode == "video" else r"[a-z0-9]{1,16}"
    return mode in ("video", "audio") and isinstance(quality, str) and bool(re.fullmatch(pattern, quality))


def valid_folder(folder):
    return isinstance(folder, str) and "\0" not in folder and Path(folder).is_absolute()


def presets_file():
    return preferences_file().with_name("presets.json")


def load_presets():
    records = read_json(presets_file(), {})
    if not isinstance(records, dict):
        return {}
    result = {}
    for name, data in records.items():
        if not name.strip() or len(name) > 60 or not isinstance(data, dict):
            continue
        folder, mode, quality = (data.get(key) for key in ("folder", "mode", "quality"))
        if valid_folder(folder) and valid_quality(mode, quality):
            result[name] = DownloadPreset(
                folder, mode, quality, data.get("single_video") is True,
                DownloadOptions.from_record(data.get("options")),
            )
    return result


def save_presets(presets):
    write_json(presets_file(), {name: asdict(preset) for name, preset in presets.items()})


@dataclass(frozen=True)
class DownloadJob:
    url: str
    folder: str
    mode: str
    quality: str
    single_video: bool
    selected: tuple[int, ...] = ()
    browser: str = "none"
    options: DownloadOptions = DownloadOptions()
    title: str = field(default="", compare=False)

    def arguments(self, can_merge):
        fmt = self.options.container_for(self.mode)
        format_args = format_args_for(self.mode, self.quality, can_merge)
        if fmt != "original":
            if self.mode == "audio":
                format_args = format_args[:2] + ["-x", "--audio-format", fmt]
            else:
                format_args += ["--merge-output-format", fmt, "--remux-video", fmt]
        if self.options.subtitles != "none":
            format_args += ["--write-subs", "--sub-langs", self.options.languages]
            if self.options.subtitles == "auto":
                format_args.append("--write-auto-subs")
        if self.options.metadata_json:
            format_args += ["--write-info-json", "--no-write-playlist-metafiles"]
        if self.options.embed_metadata:
            format_args.append("--embed-metadata")
        return download_args(
            self.url, self.folder, self.mode, self.quality, format_args,
            "--no-playlist" if self.single_video else "--yes-playlist", self.selected,
            group_playlist=self.options.playlist_folders,
        )

    def needs_ffmpeg(self):
        return self.options.embed_metadata or self.options.container_for(self.mode) != "original"

    @property
    def label(self):
        mode = _("Audio only") if self.mode == "audio" else "Video"
        if self.quality == "best":
            quality = _("Best available")
        elif self.mode == "audio":
            quality = self.quality.upper()
        else:
            quality = f"{self.quality}p"
        container = self.options.container_for(self.mode)
        if container != "original":
            quality += f" · {container.upper()}"
        return f"{mode} · {quality}"


def queue_file():
    return user_directory("XDG_STATE_HOME", ".local/state") / APP_ID / "queue.json"


def save_queue(entries):
    records = [
        {"job": asdict(job), "failed": failed}
        for job, failed in entries if job.browser == "none"
    ]
    write_json(queue_file(), records)


def load_queue():
    records = read_json(queue_file(), [])
    if not isinstance(records, list):
        return []
    entries = []
    for record in records:
        if not isinstance(record, dict) or type(record.get("failed")) is not bool:
            continue
        data = record.get("job")
        if not isinstance(data, dict) or data.get("browser") != "none":
            continue
        url, folder, mode, quality, single_video, selected = (
            data.get(name) for name in ("url", "folder", "mode", "quality", "single_video", "selected")
        )
        if not is_web_url(url):
            continue
        if not valid_folder(folder) or not valid_quality(mode, quality) or type(single_video) is not bool:
            continue
        if not isinstance(selected, list) or not all(type(index) is int and index > 0 for index in selected):
            continue
        title = data.get("title", "")
        job = DownloadJob(url, folder, mode, quality, single_video, tuple(selected),
                          options=DownloadOptions.from_record(data.get("options")),
                          title=title[:200] if isinstance(title, str) else "")
        entries.append((job, record["failed"]))
    return entries
