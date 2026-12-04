import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core import failure_message, format_args_for, format_choices, is_web_url, load_preferences, playlist_rows, save_preferences, thumbnails


VIDEO = {"vcodec": "h264", "acodec": "aac", "height": 360, "ext": "mp4"}
HD_VIDEO = {"vcodec": "vp9", "acodec": "none", "height": 1080, "ext": "webm"}
AUDIO = {"vcodec": "none", "acodec": "aac", "ext": "m4a"}
OPUS = {"vcodec": "none", "acodec": "opus", "ext": "webm"}


class FormatTests(unittest.TestCase):
    def test_exact_quality_requires_merge_for_separate_streams(self):
        media = [{"formats": [VIDEO, HD_VIDEO, AUDIO]}]
        self.assertEqual(list(format_choices(media, "video", False)), ["best", "360"])
        self.assertIn("1080", format_choices(media, "video", True))
        self.assertEqual(format_args_for("video", "1080", True),
                         ["-f", "bv[height=1080]+ba/b[height=1080]"])

    def test_only_qualities_shared_by_checked_playlist_entries(self):
        media = [{"formats": [VIDEO, HD_VIDEO, AUDIO]}, {"formats": [VIDEO, OPUS]}]
        self.assertEqual(list(format_choices(media, "video", True)), ["best", "360"])
        self.assertEqual(list(format_choices(media, "audio", False)), ["best"])

    def test_original_audio_and_mp3(self):
        media = [{"formats": [VIDEO, AUDIO]}]
        self.assertIn("m4a", format_choices(media, "audio", False))
        self.assertEqual(format_args_for("audio", "m4a", False), ["-f", "ba[ext=m4a]"])
        self.assertNotIn("mp3", format_choices(media, "audio", False))
        self.assertIn("mp3", format_choices(media, "audio", True))
        self.assertEqual(format_args_for("audio", "mp3", True)[-2:], ["--audio-format", "mp3"])
        self.assertEqual(format_choices([{"formats": [VIDEO]}], "audio", False), {})

    def test_protected_formats_are_not_offered(self):
        self.assertEqual(format_choices([{"formats": [dict(VIDEO, has_drm=True)]}], "video", False), {})


class LinkTests(unittest.TestCase):
    def test_only_http_and_https_are_accepted(self):
        self.assertTrue(is_web_url("https://example.com/v"))
        self.assertFalse(is_web_url("file:///tmp/test.mp4"))
        self.assertFalse(is_web_url("https://[invalid"))
        self.assertFalse(is_web_url("--help"))

    def test_playlist_positions_survive_missing_entries(self):
        self.assertEqual(playlist_rows({"entries": [None, {"title": "B"}, {"playlist_index": 8}]}),
                         [(2, {"title": "B"}), (8, {"playlist_index": 8})])

    def test_preview_uses_web_urls_and_youtube_fallback(self):
        entry = {"id": "BaW_jenozKc", "ie_key": "Youtube", "thumbnail": "file:///tmp/image"}
        self.assertEqual(thumbnails(entry), ["https://i.ytimg.com/vi/BaW_jenozKc/hqdefault.jpg"])

    def test_dns_error_takes_precedence_over_generic_extractor_error(self):
        self.assertIn("DNS", failure_message(["Failed to resolve", "ERROR: extractor failure"], 1))

    def test_links_cannot_smuggle_credentials_or_controls(self):
        for link in ("https://user:password@example.org/video", "https://example.org/a\tb",
                     "https://example.org:bogus/v", "https://example.org/a b"):
            self.assertFalse(is_web_url(link))
        self.assertTrue(is_web_url("https://example.org:443/a%20b"))

    def test_download_errors_give_an_action_in_italian(self):
        self.assertIn("Aggiorna motore", failure_message(["ERROR: [youtube] Sign in to confirm you’re not a bot"], 1))
        self.assertIn("FFmpeg", failure_message(["ERROR: ffprobe and ffmpeg not found"], 1))
        self.assertIn("qualità", failure_message(["ERROR: Requested format is not available"], 1))


class PreferencesTests(unittest.TestCase):
    def test_settings_validate_and_store_only_app_preferences(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.dict(os.environ, XDG_CONFIG_HOME=directory):
                self.assertEqual(load_preferences(), {})
                save_preferences(directory, "audio")
                self.assertEqual(load_preferences(), {"folder": directory, "mode": "audio"})
                file = Path(directory) / "yt-dlp-gui/preferences.json"
                file.write_text('{"folder": 4, "mode": "invalid", "cookie": "example"}')
                self.assertEqual(load_preferences(), {})
                file.write_text("{ invalid")
                self.assertEqual(load_preferences(), {})
