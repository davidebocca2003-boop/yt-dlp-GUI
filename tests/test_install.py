import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class InstallTests(unittest.TestCase):
    def test_user_install_with_spaces_keeps_existing_engine(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory) / "User Data"
            install_dir = data / "yt-dlp-gui"
            engine = install_dir / "bin/yt-dlp"
            engine.parent.mkdir(parents=True)
            engine.write_text("existing version")
            subprocess.run(
                [sys.executable, str(ROOT / "install.py"), "--no-desktop"],
                env=dict(os.environ, XDG_DATA_HOME=str(data)),
                check=True, capture_output=True, text=True,
            )
            entry = data / "applications/yt-dlp-gui.desktop"
            lines = entry.read_text().splitlines()
            self.assertIn(f'Exec=/usr/bin/python3 "{install_dir}/app.py"', lines)
            self.assertIn(f"Icon={install_dir}/assets/gui-dlp.png", lines)
            self.assertTrue((install_dir / "app.py").is_file())
            self.assertIn("Name=gui-dlp", lines)
            self.assertTrue((install_dir / "core.py").is_file())
            self.assertTrue((install_dir / "i18n.py").is_file())
            self.assertEqual((install_dir / "VERSION").read_text(), (ROOT / "VERSION").read_text())
            self.assertTrue((install_dir / "assets/gui-dlp.png").is_file())
            self.assertEqual(engine.read_text(), "existing version")
            if shutil.which("desktop-file-validate"):
                subprocess.run(["desktop-file-validate", str(entry)], check=True)
