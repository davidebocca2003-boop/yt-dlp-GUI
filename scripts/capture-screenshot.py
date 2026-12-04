"""Capture the real GTK application with local, fictional demo data."""

import json
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import DownloaderWindow, Gdk, GLib, Gtk
from core import DownloadJob, DownloadOptions


def capture(path):
    window = DownloaderWindow()
    window.resize(980, 710)
    window.binary = "yt-dlp"
    window.can_merge = True
    destination = Path(os.environ["XDG_STATE_HOME"]) / "Video"
    destination.mkdir()
    window.folder.set_filename(str(destination))
    window.download_options = DownloadOptions(playlist_folders=True, subtitles="manual",
                                             languages="it,en", metadata_json=True, container="mkv")
    url = "https://example.org/playlist/natura"
    formats = [{"height": 720, "vcodec": "h264", "acodec": "aac", "ext": "mp4"}]
    window.url.set_text(url)
    window.show_all()

    def prepare():
        window.show_results(url, json.dumps({"title": "Gite e paesaggi", "entries": [
            {"title": name, "formats": formats} for name in
            ("Un sentiero tra i larici", "Lago al mattino", "Nuvole in movimento")
        ]}), [])
        window.image.set_from_file(str(Path(__file__).resolve().parents[1] / "assets/scarica-video.png"))
        window.preview_message.set_text("")
        if window.preview_timer:
            GLib.source_remove(window.preview_timer)
            window.preview_timer = 0
        window.rows[2][0] = False
        window.update_choices()
        window.quality.set_active_id("720")
        window.append_queue(DownloadJob(url, "/tmp", "video", "720", False, (1, 2),
                                        options=window.download_options, title=window.loaded_title))
        window.refresh()
        window.status.set_text("2 video selezionati. Playlist pronta per il download.")
        GLib.timeout_add(350, save)
        return False

    def save():
        try:
            surface = window.get_window()
            screenshot = Gdk.pixbuf_get_from_window(surface, 0, 0, surface.get_width(), surface.get_height())
            screenshot.savev(str(path), "png", [], [])
        finally:
            Gtk.main_quit()
        return False

    GLib.timeout_add(200, prepare)
    GLib.timeout_add_seconds(8, Gtk.main_quit)
    Gtk.main()
    if not path.is_file():
        raise SystemExit("Impossibile catturare la finestra GTK.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as isolated:
        with patch.dict("os.environ", XDG_CONFIG_HOME=isolated, XDG_STATE_HOME=isolated):
            capture(Path(sys.argv[1]))
