"""Keep the installer able to upgrade an existing 1.1.0 install in place."""

from __future__ import annotations

import unittest
from pathlib import Path


ISS_PATH = Path(__file__).resolve().parents[1] / "installer" / "WindowsAudioDeviceSwitcher.iss"
ORIGINAL_APP_ID = "AppId={{A7C4E2B1-9D58-4F30-8A16-5C3E7B9D2F04}"


class InstallerUpgradeTests(unittest.TestCase):
    def test_version_is_above_1_1_0(self) -> None:
        text = ISS_PATH.read_text(encoding="utf-8")
        self.assertIn('#define MyAppVersion "1.2.0"', text)
        self.assertNotIn('#define MyAppVersion "1.1.0"', text)

    def test_app_id_matches_the_1_1_0_installer(self) -> None:
        text = ISS_PATH.read_text(encoding="utf-8")
        self.assertIn(ORIGINAL_APP_ID, text)
        self.assertIn(r"DefaultDirName={localappdata}\WindowsAudioDeviceSwitcher", text)


if __name__ == "__main__":
    unittest.main()
