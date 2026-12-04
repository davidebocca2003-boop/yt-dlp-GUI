import hashlib
import unittest
from unittest.mock import patch

from update_engine import verified_asset


class UpdateTests(unittest.TestCase):
    def test_release_asset_is_verified(self):
        payload = b"release binary"
        digest = hashlib.sha256(payload).hexdigest()
        with patch("update_engine.fetch", side_effect=[f"{digest} *yt-dlp\n".encode(), payload]):
            self.assertEqual(verified_asset("https://example.com", "yt-dlp", "SHA2-256SUMS", 500), payload)

    def test_mismatch_and_missing_asset_are_rejected(self):
        payload = b"release binary"
        digest = hashlib.sha256(payload).hexdigest()
        with patch("update_engine.fetch", side_effect=[f"{digest} yt-dlp\n".encode(), b"wrong"]):
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                verified_asset("https://example.com", "yt-dlp", "SHA2-256SUMS", 500)
        with patch("update_engine.fetch", return_value=f"{digest} another-asset\n".encode()):
            with self.assertRaisesRegex(ValueError, "Checksum"):
                verified_asset("https://example.com", "yt-dlp", "SHA2-256SUMS", 500)
