"""Use Firefox to discover media that yt-dlp cannot extract from the page HTML."""

import functools
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from core import DownloadJob, DownloadOptions, format_choices


ROOT = Path(__file__).resolve().parents[1]
BROWSER = shutil.which("firefox") or shutil.which("firefox-esr")


class FixtureHandler(SimpleHTTPRequestHandler):
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".m3u8": "application/vnd.apple.mpegurl",
        ".mpd": "application/dash+xml",
    }

    def log_message(self, *_args):
        pass

    def log_request(self, code="-", size="-"):
        self.server.requests.append((urlsplit(self.path).path, code))


@unittest.skipUnless(BROWSER and all(shutil.which(exe) for exe in
                     ("node", "yt-dlp", "ffmpeg", "ffprobe")), "Requires Firefox, Node.js, yt-dlp and FFmpeg")
class StreamBrowserTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        handler = functools.partial(FixtureHandler, directory=self.root)
        try:
            server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        except PermissionError:
            self.skipTest("Local listening sockets are unavailable")
        server.requests = self.requests = []
        self.base = f"http://127.0.0.1:{server.server_port}"
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server_thread.join, 5)
        self.addCleanup(server.shutdown)
        self.destination = self.root / "downloads"

        self.ffmpeg(
            "-f", "lavfi", "-i", "testsrc2=size=128x72:rate=25", "-f", "lavfi", "-i",
            "sine=frequency=600:sample_rate=44100", "-t", "2", "-c:v", "libx264",
            "-threads", "1", "-g", "25", "-c:a", "aac", "sample.mp4",
        )

    def ffmpeg(self, *args):
        subprocess.run(["ffmpeg", "-v", "error", *args], cwd=self.root, check=True, timeout=15)

    def page(self, script):
        (self.root / "index.html").write_text(
            '<title>Browser fixture</title><script src="/player.js" defer></script>',
            encoding="utf-8",
        )
        (self.root / "player.js").write_text("setTimeout(() => {" + script + "}, 800);", encoding="utf-8")
        return self.base + "/index.html"

    def run_app(self, arguments):
        result = subprocess.run(
            [sys.executable, ROOT / "stream_download.py", "yt-dlp", "--ignore-config",
             "--socket-timeout", "6", *arguments],
            capture_output=True, text=True, timeout=70,
        )
        self.assertNotIn("signature=", result.stdout + result.stderr)
        self.assertEqual(result.returncode, 0, f"{result.stderr}{result.stdout}\nRequests: {self.requests}")
        return result.stdout

    def probe(self, extension):
        outputs = list(self.destination.glob(f"Browser fixture*{extension}"))
        self.assertEqual(len(outputs), 1, list(self.destination.iterdir()))
        output = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", outputs[0]],
            text=True, timeout=10,
        )
        return set(output.splitlines())

    def test_hls_analysis_and_queue_download_use_the_same_page_link(self):
        self.ffmpeg("-i", "sample.mp4", "-c", "copy", "-f", "hls", "-hls_time", "1",
                    "-hls_playlist_type", "vod", "video.m3u8")
        (self.root / "master.m3u8").write_text(
            "#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=200000,RESOLUTION=128x72\nvideo.m3u8\n",
            encoding="utf-8",
        )
        page = self.page('fetch("/master.m3u8?signature=test");')
        info = json.loads(self.run_app(["--yes-playlist", "--no-flat-playlist", "--ignore-errors",
                                       "--dump-single-json", "--", page]))
        self.assertEqual(info["title"], "Browser fixture")
        self.assertIn("72", format_choices([info], "video", True))
        job = DownloadJob(page, str(self.destination), "video", "72", False)
        self.run_app(job.arguments(can_merge=True))
        self.assertEqual(self.probe(".mp4"), {"video", "audio"})

    def test_dash_download_can_save_audio_only(self):
        self.ffmpeg("-i", "sample.mp4", "-c", "copy", "-f", "dash", "-seg_duration", "1", "sample.mpd")
        page = self.page('fetch("/sample.mpd?signature=test");')
        job = DownloadJob(page, str(self.destination), "audio", "best", False,
                          options=DownloadOptions(container="mp3"))
        self.run_app(job.arguments(can_merge=True))
        self.assertEqual(self.probe(".mp3"), {"audio"})

    def test_video_element_provides_a_direct_download(self):
        page = self.page('const video = document.createElement("video"); video.muted = true; '
                         'video.src = "/sample.mp4?signature=test"; document.body.append(video); video.play();')
        job = DownloadJob(page, str(self.destination), "video", "best", True)
        self.run_app(job.arguments(can_merge=True))
        self.assertEqual(self.probe(".mp4"), {"video", "audio"})
