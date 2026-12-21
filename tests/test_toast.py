"""Unit tests for shortcut-switch notification text and placement."""

from __future__ import annotations

import unittest

from toast import (
    TOAST_DURATION_MS,
    TOAST_HEIGHT,
    TOAST_MARGIN,
    TOAST_WIDTH,
    bottom_right_position,
    toast_detail_text,
    toast_device_text,
    toast_title,
)


class ToastMessageTests(unittest.TestCase):
    def test_device_name_is_shown(self) -> None:
        self.assertEqual(toast_device_text("Headset Microphone"), "Headset Microphone")
        self.assertEqual(toast_title(), "Playback output")
        self.assertEqual(toast_detail_text(), "Default + Communications")

    def test_blank_device_name_falls_back(self) -> None:
        self.assertEqual(toast_device_text("   "), "Unknown device")

    def test_toast_hides_after_a_few_seconds(self) -> None:
        self.assertGreaterEqual(TOAST_DURATION_MS, 2000)
        self.assertLessEqual(TOAST_DURATION_MS, 5000)


class ToastPlacementTests(unittest.TestCase):
    def test_places_toast_in_bottom_right_of_work_area(self) -> None:
        x, y = bottom_right_position(0, 0, 1920, 1040)
        self.assertEqual(x, 1920 - TOAST_WIDTH - TOAST_MARGIN)
        self.assertEqual(y, 1040 - TOAST_HEIGHT - TOAST_MARGIN)

    def test_respects_offset_work_area(self) -> None:
        x, y = bottom_right_position(100, 50, 1380, 800, width=300, height=80, margin=20)
        self.assertEqual(x, 1380 - 300 - 20)
        self.assertEqual(y, 800 - 80 - 20)

    def test_keeps_toast_inside_small_work_area(self) -> None:
        x, y = bottom_right_position(0, 0, 200, 120, width=340, height=92, margin=16)
        self.assertEqual(x, 16)
        self.assertEqual(y, 16)


if __name__ == "__main__":
    unittest.main()
