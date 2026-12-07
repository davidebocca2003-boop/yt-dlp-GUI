"""Exercise the actual yt-dlp CLI without contacting an online service."""

import json
import shutil
import subprocess
import tempfile
import unittest
import wave
from pathlib import Path

from core import DownloadJob, DownloadOptions


@unittest.skipUnless(shutil.which("yt-dlp"), "Requires yt-dlp")
class DownloadIntegrationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root / "sample.wav"
        with wave.open(str(self.source), "wb") as stream:
            stream.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
            stream.writeframes(b"\0\0" * 8000)
        subtitles = self.root / "sample.en.vtt"
        subtitles.write_text("WEBVTT\n\n00:00:00.000 --> 00:00:01.000\nSample\n", encoding="utf-8")
        self.info = self.root / "fixture.json"
        self.info.write_text(json.dumps({
            "id": "sample",
            "title": "Sample",
            "extractor": "generic",
            "extractor_key": "Generic",
            "playlist": "Sample playlist",
            "playlist_index": 2,
            "formats": [{
                "url": self.source.as_uri(), "format_id": "wav", "ext": "wav",
                "vcodec": "none", "acodec": "pcm_s16le",
            }],
            "subtitles": {"en": [{"ext": "vtt", "url": subtitles.as_uri()}]},
        }), encoding="utf-8")
        self.destination = self.root / "downloads"

    def run_download(self, options, *, can_merge=False):
        job = DownloadJob("https://example.org/sample", str(self.destination), "audio",
                          "best", False, options=options)
        arguments = job.arguments(can_merge)
        # Read the same metadata structure that an extractor supplies, using only local fixture files.
        self.assertEqual(arguments[-2:], ["--", job.url])
        result = subprocess.run(
            ["yt-dlp", "--ignore-config", "--enable-file-urls", "--load-info-json",
             str(self.info), *arguments[:-2]],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_playlist_download_writes_audio_subtitles_and_metadata(self):
        self.run_download(DownloadOptions(
            playlist_folders=True, subtitles="manual", languages="en", metadata_json=True
        ))
        folder = self.destination / "Playlist - Sample playlist"
        prefix = "002 - Sample [sample] [audio]"
        self.assertEqual((folder / f"{prefix}.wav").read_bytes(), self.source.read_bytes())
        self.assertIn("Sample", (folder / f"{prefix}.en.vtt").read_text())
        metadata = json.loads((folder / f"{prefix}.info.json").read_text())
        self.assertEqual(metadata["id"], "sample")

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Requires FFmpeg")
    def test_audio_conversion_produces_a_valid_mp3(self):
        self.run_download(DownloadOptions(container="mp3"), can_merge=True)
        output = self.destination / "Sample [sample] [audio].mp3"
        self.assertTrue(output.is_file())
        codec = subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
             "stream=codec_name", "-of", "csv=p=0", str(output)],
            text=True, timeout=15,
        )
        self.assertEqual(codec.strip(), "mp3")
