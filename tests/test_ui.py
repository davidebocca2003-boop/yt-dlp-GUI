import json
import os
import tempfile
import unittest
from unittest.mock import patch

try:
    from app import DownloaderWindow, Gtk
except ImportError:
    DownloaderWindow = None


@unittest.skipUnless(DownloaderWindow and Gtk.init_check()[0], "Serve un display GTK o Xvfb")
class WindowTests(unittest.TestCase):
    def test_playlist_formats_and_audio_in_window(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.dict(os.environ, XDG_CONFIG_HOME=directory):
                window = DownloaderWindow()
                self.addCleanup(window.destroy)
                window.show_all()
                link = "https://example.com/playlist"
                window.url.set_text(link)
                window.show_results(link, json.dumps({"entries": [
                    {"title": "Video", "formats": [
                        {"height": 720, "vcodec": "h264", "acodec": "aac"},
                        {"vcodec": "none", "acodec": "aac", "ext": "m4a"},
                    ]},
                ]}), [])
                self.assertIn("720", window.choices)
                window.mode.set_active_id("audio")
                self.assertIn("m4a", window.choices)
                self.assertTrue(window.download_button.get_sensitive())
                window.single_video.set_active(True)
                self.assertEqual(window.playlist_option(), "--no-playlist")
                self.assertFalse(window.download_button.get_sensitive())
