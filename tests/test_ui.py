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

    def test_queue_continues_after_error_and_keeps_interrupted_job(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.dict(os.environ, XDG_CONFIG_HOME=directory):
                window = DownloaderWindow()
                self.addCleanup(window.destroy)
                window.binary = "yt-dlp-test"
                links = [f"https://example.com/{number}" for number in range(3)]
                for link in links:
                    window.append_queue(["--", link], "none", "Video")
                with patch.object(window, "start", return_value=True) as start:
                    window.start_queue()
                    self.assertEqual(start.call_args.args[0][-1], links[0])
                    window.finished(1, "", ["ERROR: link non disponibile"], [], None)
                    self.assertTrue(window.queue[0][2].startswith("Errore"))
                    self.assertEqual(start.call_args.args[0][-1], links[1])
                    window.cancelled = True
                    window.finished(-15, "", [], [], None)
                    self.assertEqual([row[2] for row in window.queue][1:], ["In coda", "In coda"])
                    self.assertEqual(start.call_count, 2)
                    window.cancelled = False
                    window.start_queue()
                    self.assertEqual(start.call_args.args[0][-1], links[1])
                    window.finished(0, "", [], [], None)
                    self.assertEqual(window.queue[1][2], "Completato")
                    self.assertEqual(start.call_args.args[0][-1], links[2])
                    window.finished(0, "", [], [], None)
                    self.assertEqual(window.queue[2][2], "Completato")
                    self.assertIsNone(window.queue_active)

    def test_queue_skips_exact_duplicates_but_keeps_other_formats(self):
        window = DownloaderWindow()
        self.addCleanup(window.destroy)
        link = "https://example.com/video"
        args = ["-f", "b", "--", link]
        self.assertTrue(window.append_queue(args, "none", "Video"))
        self.assertFalse(window.append_queue(args.copy(), "none", "Video"))
        self.assertTrue(window.append_queue(["-f", "ba", "--", link], "none", "Audio"))
        self.assertEqual(len(window.queue), 2)

    def test_paste_opens_the_batch_dialog_with_multiple_links(self):
        window = DownloaderWindow()
        self.addCleanup(window.destroy)
        clipboard = "https://example.com/video\nhttps://example.com/playlist"
        with patch.object(window, "enqueue_links") as enqueue:
            window.set_pasted_link(None, clipboard)
            enqueue.assert_called_once_with(initial_text=clipboard)
