import os
import tempfile
import unittest
from unittest.mock import patch

from core import load_preferences, save_preferences
from i18n import default_language, set_language, translate


class LanguageTests(unittest.TestCase):
    def tearDown(self):
        set_language("en")

    def test_existing_preferences_can_remember_language(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.dict(os.environ, XDG_CONFIG_HOME=directory):
                save_preferences(directory, "audio", language="it")
                save_preferences(directory, "video")
                self.assertEqual(load_preferences(), {"folder": directory, "mode": "video", "language": "it"})

    def test_language_and_placeholders(self):
        set_language("it")
        self.assertEqual(translate("Link {current} of {total}", current=2, total=3), "Link 2 di 3")
        set_language("en")
        self.assertEqual(translate("Link {current} of {total}", current=2, total=3), "Link 2 of 3")

    def test_default_follows_desktop_language(self):
        with patch.dict(os.environ, {"LANG": "it_IT.UTF-8"}, clear=True):
            self.assertEqual(default_language(), "it")
        with patch.dict(os.environ, {"LANG": "fr_FR.UTF-8"}, clear=True):
            self.assertEqual(default_language(), "en")
