import json
import os
import tempfile
import unittest
from unittest.mock import patch

from core import DownloadJob

try:
    from app import DownloaderWindow, Gtk
except ImportError:
    DownloaderWindow = None


@unittest.skipUnless(DownloaderWindow and Gtk.init_check()[0], "Requires a GTK display or Xvfb")
class WindowTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        env = patch.dict(os.environ, XDG_STATE_HOME=directory.name, XDG_CONFIG_HOME=directory.name, LC_ALL="C.UTF-8")
        env.start()
        self.addCleanup(env.stop)

    def test_playlist_formats_and_audio_in_window(self):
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
        window = DownloaderWindow()
        self.addCleanup(window.destroy)
        window.binary = "yt-dlp-test"
        links = [f"https://example.com/{number}" for number in range(3)]
        for link in links:
            window.append_queue(DownloadJob(link, "/tmp", "video", "best", True))
        with patch.object(window, "start", return_value=True) as start:
            window.start_queue()
            self.assertEqual(start.call_args.args[0][-1], links[0])
            window.finished(1, "", ["ERROR: link unavailable"], [], None)
            self.assertTrue(window.queue[0][2].startswith("Failed"))
            self.assertEqual(start.call_args.args[0][-1], links[1])
            window.cancelled = True
            window.finished(-15, "", [], [], None)
            self.assertEqual([row[2] for row in window.queue][1:], ["Queued", "Queued"])
            self.assertEqual(start.call_count, 2)
            window.cancelled = False
            window.start_queue()
            self.assertEqual(start.call_args.args[0][-1], links[1])
            window.finished(0, "", [], [], None)
            self.assertEqual(window.queue[1][2], "Completed")
            self.assertEqual(start.call_args.args[0][-1], links[2])
            window.finished(0, "", [], [], None)
            self.assertEqual(window.queue[2][2], "Completed")
            self.assertIsNone(window.queue_active)

    def test_queue_skips_exact_duplicates_but_keeps_other_formats(self):
        window = DownloaderWindow()
        self.addCleanup(window.destroy)
        link = "https://example.com/video"
        job = DownloadJob(link, "/tmp", "video", "best", True)
        self.assertTrue(window.append_queue(job))
        self.assertFalse(window.append_queue(DownloadJob(link, "/tmp", "video", "best", True)))
        self.assertTrue(window.append_queue(DownloadJob(link, "/tmp", "audio", "best", True)))
        self.assertEqual(len(window.queue), 2)

    def test_paste_opens_the_batch_dialog_with_multiple_links(self):
        window = DownloaderWindow()
        self.addCleanup(window.destroy)
        clipboard = "https://example.com/video\nhttps://example.com/playlist"
        with patch.object(window, "enqueue_links") as enqueue:
            window.set_pasted_link(None, clipboard)
            enqueue.assert_called_once_with(initial_text=clipboard)

    def test_queue_restores_pending_links_and_clears_completed(self):
        first = DownloaderWindow()
        self.addCleanup(first.destroy)
        pending = DownloadJob("https://example.com/pending", "/tmp", "video", "720", True)
        done = DownloadJob("https://example.com/done", "/tmp", "audio", "best", True)
        first.append_queue(pending)
        first.append_queue(done)
        first.queue[1][2] = "Completed"
        first.remember_queue()
        first.clear_completed()
        self.assertEqual(len(first.queue), 1)
        second = DownloaderWindow()
        self.addCleanup(second.destroy)
        self.assertEqual(len(second.queue), 1)
        self.assertEqual(second.queue[0][3], pending)

    def test_preset_reuses_format_folder_and_download_options(self):
        from app import OptionsDialog
        from core import DownloadOptions, DownloadPreset

        window = DownloaderWindow()
        self.addCleanup(window.destroy)
        window.can_merge = True
        options = DownloadOptions(True, "manual", "it,en", True, False, "mkv")
        window.apply_preset(DownloadPreset("/tmp", "video", "720", False, options))
        self.assertEqual(window.requested_quality(), "720")
        self.assertEqual(window.download_options, options)
        self.assertEqual(window.folder.get_filename(), "/tmp")
        dialog = OptionsDialog(window)
        self.addCleanup(dialog.destroy)
        self.assertEqual(dialog.read_options(), options)
        dialog.languages.set_text("--invalid - value")
        self.assertFalse(dialog.apply_button.get_sensitive())

    def test_analyzed_video_can_be_queued_with_a_title_while_queue_runs(self):
        window = DownloaderWindow()
        self.addCleanup(window.destroy)
        link = "https://example.org/lezione"
        window.url.set_text(link)
        window.show_results(link, json.dumps({"title": "A lesson", "formats": [
            {"height": 720, "vcodec": "h264", "acodec": "aac", "ext": "mp4"},
        ]}), [])
        window.quality.set_active_id("720")
        window.enqueue_selection()
        self.assertEqual(window.queue[0][0], "A lesson")
        self.assertEqual(window.queue[0][3].quality, "720")
        window.queue[0][2] = "Downloading"
        window.queue_active = window.queue[0].iter
        window.queue_total = 1
        window.quality.set_active_id("best")
        with patch.object(window, "process", object()):
            window.refresh()
            self.assertTrue(window.add_queue_button.get_sensitive())
            self.assertTrue(window.add_links_button.get_sensitive())
            self.assertFalse(window.download_button.get_sensitive())
            window.enqueue_selection()
        self.assertEqual(len(window.queue), 2)
        self.assertEqual(window.queue_total, 2)

    def test_language_selection_is_applied_when_reopened(self):
        window = DownloaderWindow()
        self.addCleanup(window.destroy)
        self.assertEqual(window.analyze_button.get_label(), "Analyze")
        window.language_choice.set_active_id("it")
        self.assertIn("Restart", window.status.get_text())
        second = DownloaderWindow()
        self.addCleanup(second.destroy)
        self.assertEqual(second.analyze_button.get_label(), "Analizza")
        self.assertEqual(second.add_queue_button.get_label(), "Accoda video")
        self.assertTrue(second.get_title().startswith("gui-dlp"))
        from i18n import set_language
        self.addCleanup(set_language, "en")
