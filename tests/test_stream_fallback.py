import json
import unittest
from unittest.mock import patch

from stream_download import fallback_allowed, resolve_download


class StreamFallbackTests(unittest.TestCase):
    def test_normal_yt_dlp_download_stays_on_the_normal_path(self):
        with patch("stream_download.run_downloader", return_value=(0, "", "")) as run:
            with patch("stream_download.discover_streams") as discover:
                self.assertEqual(resolve_download(["yt-dlp", "--", "https://example.test/video"])[0], 0)
                discover.assert_not_called()
                run.assert_called_once()

    def test_failed_page_analysis_uses_the_captured_manifest_without_exposing_it(self):
        page = "https://example.test/watch"
        manifest = "https://media.example.test/private-manifest.mpd?signature=example"
        commands = []

        def run(command, *, analyze, stream_url=None):
            commands.append((command, stream_url))
            if stream_url is None:
                return 1, "null", "ERROR: Unsupported URL"
            return 0, json.dumps({"id": "secret", "url": manifest, "formats": [
                {"height": 720, "vcodec": "h264", "acodec": "aac", "url": manifest}
            ]}), ""

        with patch("stream_download.run_downloader", side_effect=run):
            with patch("stream_download.discover_streams", return_value={
                "title": "A program", "streams": [{"url": manifest, "headers": {"Referer": "https://example.test/"}}]
            }):
                code, output, errors = resolve_download(
                    ["yt-dlp", "--dump-single-json", "--cookies-from-browser", "firefox", "--", page]
                )
        self.assertEqual((code, errors), (0, ""))
        self.assertEqual(json.loads(output)["title"], "A program")
        self.assertNotIn("signature", output)
        command, stdin_url = commands[1]
        self.assertEqual(stdin_url, manifest)
        self.assertNotIn(manifest, command)
        self.assertNotIn("--cookies-from-browser", command)
        self.assertIn("Referer:https://example.test/", command)

    def test_drm_and_authentication_failures_do_not_trigger_fallback(self):
        for error in ("ERROR: This video is DRM protected", "ERROR: HTTP Error 401: Unauthorized",
                      "ERROR: Sign in to confirm your age", "ERROR: Requested format is not available"):
            self.assertFalse(fallback_allowed(error))

    def test_queue_download_reuses_format_and_retries_with_a_fresh_manifest(self):
        page = "https://example.test/watch"
        candidate = "https://example.test/stream.m3u8"
        command = ["yt-dlp", "-f", "b[height=720]", "-P", "/tmp", "--write-subs", "--", page]
        with patch("stream_download.run_downloader", side_effect=[(1, "", "ERROR: No video found"), (0, "", "")]) as run:
            with patch("stream_download.discover_streams", return_value={
                "title": "Program", "streams": [{"url": candidate, "headers": {}}]
            }):
                self.assertEqual(resolve_download(command)[0], 0)
        fallback = run.call_args.args[0]
        self.assertIn("b[height=720]", fallback)
        self.assertIn("--write-subs", fallback)
        self.assertEqual(run.call_args.kwargs["stream_url"], candidate)
