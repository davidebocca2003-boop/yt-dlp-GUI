import unittest

from core import download_args, queued_links


class QueueTests(unittest.TestCase):
    def test_many_links_preserve_order_and_ignore_invalid_lines(self):
        links, invalid = queued_links(
            " https://example.com/first\n\n--help\nhttp://example.org/playlist\nfile:///tmp/test "
        )
        self.assertEqual(links, ["https://example.com/first", "http://example.org/playlist"])
        self.assertEqual(invalid, 2)

    def test_jobs_keep_the_exact_format_and_selected_playlist_items(self):
        args = download_args("https://example.org/list", "/tmp/my videos", "video", "720",
                             ["-f", "b[height=720]"], "--yes-playlist", (2, 4))
        self.assertEqual(args[-4:], ["--playlist-items", "2,4", "--", "https://example.org/list"])
        self.assertIn("%(title).170B [%(id)s] [720p].%(ext)s", args)
        self.assertIn("/tmp/my videos", args)

    def test_bulk_playlist_keeps_all_items_and_native_audio(self):
        args = download_args("https://example.org/list", "/tmp/audio", "audio", "best",
                             ["-f", "ba"], "--yes-playlist")
        self.assertNotIn("--playlist-items", args)
        self.assertIn("--no-abort-on-error", args)
        self.assertIn("ba", args)
        self.assertIn("%(title).170B [%(id)s] [audio].%(ext)s", args)
