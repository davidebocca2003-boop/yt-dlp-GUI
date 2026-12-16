import os
import tempfile
import unittest
from unittest.mock import patch

from core import DownloadJob, DownloadOptions, DownloadPreset, load_presets, load_queue, save_presets, save_queue


class OptionsTests(unittest.TestCase):
    def test_video_options_and_playlist_path_are_composed(self):
        options = DownloadOptions(True, "auto", "it,en", True, True, "mkv")
        job = DownloadJob("https://example.org/list", "/tmp", "video", "720", False, (2,), options=options)
        args = job.arguments(True)
        self.assertIn("%(playlist&Playlist - {:.85}|.).105B/%(playlist_index&{:03d} - |)s", args[args.index("-o") + 1])
        self.assertIn("--write-subs", args)
        self.assertIn("--write-auto-subs", args)
        self.assertEqual(args[args.index("--sub-langs") + 1], "it,en")
        self.assertIn("--write-info-json", args)
        self.assertIn("--embed-metadata", args)
        self.assertEqual(args[args.index("--remux-video") + 1], "mkv")

    def test_audio_conversion_overrides_the_old_mp3_conversion(self):
        job = DownloadJob("https://example.org/v", "/tmp", "audio", "mp3", True,
                          options=DownloadOptions(container="flac"))
        args = job.arguments(True)
        self.assertEqual(args.count("--audio-format"), 1)
        self.assertEqual(args[args.index("--audio-format") + 1], "flac")

    def test_presets_and_queue_preserve_options(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.dict(os.environ, XDG_CONFIG_HOME=directory, XDG_STATE_HOME=directory):
                options = DownloadOptions(metadata_json=True, subtitles="manual", languages="it")
                preset = DownloadPreset(directory, "video", "720", False, options)
                save_presets({"Lessons": preset})
                self.assertEqual(load_presets(), {"Lessons": preset})
                job = DownloadJob("https://example.org/v", directory, "video", "720", False, options=options)
                save_queue([(job, False)])
                self.assertEqual(load_queue(), [(job, False)])
