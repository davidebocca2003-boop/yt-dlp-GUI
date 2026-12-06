import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core import DownloadJob, load_queue, queue_file, save_queue


class QueueStorageTests(unittest.TestCase):
    def test_round_trip_preserves_selection_and_excludes_browser_sessions(self):
        with tempfile.TemporaryDirectory() as state:
            with patch.dict(os.environ, XDG_STATE_HOME=state):
                first = DownloadJob("https://example.com/playlist", state, "video", "720", False, (2, 4), title="Lessons")
                error = DownloadJob("https://example.com/audio", state, "audio", "m4a", True)
                private = DownloadJob("https://example.com/private", state, "video", "best", True, browser="firefox")
                save_queue([(first, False), (error, True), (private, False)])
                restored = load_queue()
                self.assertEqual(restored, [(first, False), (error, True)])
                self.assertEqual(restored[0][0].title, "Lessons")
                self.assertNotIn("private", queue_file().read_text())

    def test_invalid_records_are_ignored_and_commands_are_rebuilt(self):
        with tempfile.TemporaryDirectory() as state:
            with patch.dict(os.environ, XDG_STATE_HOME=state):
                job = DownloadJob("https://example.com/list", state, "video", "720", False, (3,))
                save_queue([(job, False)])
                path = queue_file()
                path.write_text(path.read_text().replace('"720"', '"--exec=invalid"'))
                self.assertEqual(load_queue(), [])
                path.write_text("invalid json")
                self.assertEqual(load_queue(), [])
                args = job.arguments(True)
                self.assertEqual(args[-4:], ["--playlist-items", "3", "--", job.url])
                self.assertIn("bv[height=720]+ba/b[height=720]", args)
