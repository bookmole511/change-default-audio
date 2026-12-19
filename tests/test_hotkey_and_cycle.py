"""Unit tests for shortcut parsing and playback-output cycling."""

from __future__ import annotations

import unittest
from dataclasses import dataclass

from config import AppConfig, _coerce_hotkey
from hotkey import DEFAULT_HOTKEY, format_hotkey, parse_hotkey
from output_cycle import next_output_device


@dataclass
class FakeDevice:
    name: str
    is_default: bool = False
    is_communications: bool = False
    is_missing: bool = False


class HotkeyParsingTests(unittest.TestCase):
    def test_default_hotkey_parses(self) -> None:
        modifiers, virtual_key = parse_hotkey(DEFAULT_HOTKEY)
        self.assertEqual(modifiers, 0x0002 | 0x0001)
        self.assertEqual(virtual_key, 0x41)
        self.assertEqual(format_hotkey(DEFAULT_HOTKEY), "Ctrl+Alt+A")

    def test_rejects_missing_modifier(self) -> None:
        with self.assertRaises(ValueError):
            parse_hotkey("a")

    def test_invalid_config_hotkey_falls_back(self) -> None:
        self.assertEqual(_coerce_hotkey("not-a-hotkey"), DEFAULT_HOTKEY)
        self.assertEqual(AppConfig().hotkey, DEFAULT_HOTKEY)
        self.assertTrue(AppConfig().hotkey_enabled)


class OutputCycleTests(unittest.TestCase):
    def test_cycles_from_both_device_to_next(self) -> None:
        devices = [
            FakeDevice("Speakers", is_default=True, is_communications=True),
            FakeDevice("Headset"),
            FakeDevice("HDMI"),
        ]
        nxt = next_output_device(devices)
        self.assertIsNotNone(nxt)
        self.assertEqual(nxt.name, "Headset")

    def test_wraps_to_first_device(self) -> None:
        devices = [
            FakeDevice("Speakers"),
            FakeDevice("Headset", is_default=True, is_communications=True),
        ]
        nxt = next_output_device(devices)
        self.assertIsNotNone(nxt)
        self.assertEqual(nxt.name, "Speakers")

    def test_uses_default_when_roles_are_split(self) -> None:
        devices = [
            FakeDevice("Speakers", is_default=True),
            FakeDevice("Headset", is_communications=True),
            FakeDevice("HDMI"),
        ]
        nxt = next_output_device(devices)
        self.assertIsNotNone(nxt)
        self.assertEqual(nxt.name, "Headset")

    def test_skips_missing_devices(self) -> None:
        devices = [
            FakeDevice("Speakers", is_default=True, is_communications=True),
            FakeDevice("Headset", is_missing=True),
            FakeDevice("HDMI"),
        ]
        nxt = next_output_device(devices)
        self.assertIsNotNone(nxt)
        self.assertEqual(nxt.name, "HDMI")

    def test_single_connected_device_is_returned(self) -> None:
        devices = [
            FakeDevice("Speakers", is_missing=True),
            FakeDevice("Headset"),
        ]
        nxt = next_output_device(devices)
        self.assertIsNotNone(nxt)
        self.assertEqual(nxt.name, "Headset")

    def test_no_connected_device_returns_none(self) -> None:
        devices = [FakeDevice("Headset", is_missing=True)]
        self.assertIsNone(next_output_device(devices))


if __name__ == "__main__":
    unittest.main()
