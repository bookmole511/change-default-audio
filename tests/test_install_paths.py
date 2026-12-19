"""Unit tests for install/runtime data paths."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from config import resolve_data_dir


class InstallPathTests(unittest.TestCase):
    def test_source_checkout_uses_project_folder(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            source_dir = Path(raw)
            resolved = resolve_data_dir(frozen=False, source_dir=source_dir)
            self.assertEqual(resolved, source_dir)

    def test_frozen_build_uses_writable_exe_folder(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            exe_dir = Path(raw) / "app"
            fallback_dir = Path(raw) / "appdata"
            resolved = resolve_data_dir(
                frozen=True,
                exe_dir=exe_dir,
                fallback_dir=fallback_dir,
            )
            self.assertEqual(resolved, exe_dir)
            self.assertTrue(exe_dir.exists())

    def test_frozen_build_falls_back_when_exe_folder_is_not_writable(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            blocker = Path(raw) / "not_a_directory"
            blocker.write_text("nope", encoding="utf-8")
            fallback_dir = Path(raw) / "appdata"
            resolved = resolve_data_dir(
                frozen=True,
                exe_dir=blocker,
                fallback_dir=fallback_dir,
            )
            self.assertEqual(resolved, fallback_dir)
            self.assertTrue(fallback_dir.exists())


if __name__ == "__main__":
    unittest.main()
