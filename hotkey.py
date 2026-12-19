"""Global keyboard shortcut support for Windows audio output switching."""

from __future__ import annotations

import ctypes
import logging
import sys
import threading
from ctypes import wintypes
from typing import Callable


LOGGER = logging.getLogger(__name__)

DEFAULT_HOTKEY = "ctrl+alt+a"

MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_WIN = 0x0008
MOD_NOREPEAT = 0x4000
WM_HOTKEY = 0x0312
WM_QUIT = 0x0012
HOTKEY_ID = 1

MODIFIER_MAP = {
    "ctrl": MOD_CONTROL,
    "control": MOD_CONTROL,
    "alt": MOD_ALT,
    "shift": MOD_SHIFT,
    "win": MOD_WIN,
    "windows": MOD_WIN,
}
MODIFIER_LABELS = {
    "ctrl": "Ctrl",
    "control": "Ctrl",
    "alt": "Alt",
    "shift": "Shift",
    "win": "Win",
    "windows": "Win",
}
VK_MAP = {
    **{chr(code).lower(): code for code in range(0x41, 0x5B)},
    **{str(number): 0x30 + number for number in range(10)},
    **{f"f{number}": 0x70 + number - 1 for number in range(1, 13)},
}


class MSG(ctypes.Structure):
    _fields_ = [
        ("hwnd", wintypes.HWND),
        ("message", wintypes.UINT),
        ("wParam", wintypes.WPARAM),
        ("lParam", wintypes.LPARAM),
        ("time", wintypes.DWORD),
        ("pt", wintypes.POINT),
    ]


def normalize_hotkey(spec: str) -> str:
    """Return a lowercase plus-separated hotkey string."""

    parts = [part.strip().lower() for part in spec.replace("-", "+").split("+") if part.strip()]
    return "+".join(parts)


def parse_hotkey(spec: str) -> tuple[int, int]:
    """Parse a hotkey such as 'ctrl+alt+a' into RegisterHotKey modifiers and a virtual-key code."""

    parts = [part for part in normalize_hotkey(spec).split("+") if part]
    if not parts:
        raise ValueError("단축키가 비어 있습니다.")

    modifiers = 0
    virtual_key: int | None = None
    for part in parts:
        if part in MODIFIER_MAP:
            modifiers |= MODIFIER_MAP[part]
            continue
        if part not in VK_MAP:
            raise ValueError(f"지원하지 않는 단축키입니다: {spec}")
        if virtual_key is not None:
            raise ValueError(f"단축키에는 키가 하나만 있어야 합니다: {spec}")
        virtual_key = VK_MAP[part]

    if virtual_key is None:
        raise ValueError(f"단축키에 키가 없습니다: {spec}")
    if modifiers == 0:
        raise ValueError("단축키에는 Ctrl, Alt, Shift, Win 중 하나 이상이 필요합니다.")
    return modifiers, virtual_key


def format_hotkey(spec: str) -> str:
    """Return a display label such as 'Ctrl+Alt+A'."""

    labels: list[str] = []
    for part in normalize_hotkey(spec).split("+"):
        if not part:
            continue
        if part in MODIFIER_LABELS:
            labels.append(MODIFIER_LABELS[part])
        elif len(part) == 1:
            labels.append(part.upper())
        else:
            labels.append(part.upper())
    return "+".join(labels) if labels else spec


class GlobalHotkey:
    """Register a system-wide Windows hotkey on a dedicated message-loop thread."""

    def __init__(self, spec: str, callback: Callable[[], None]) -> None:
        self.spec = spec
        self.callback = callback
        self._thread: threading.Thread | None = None
        self._thread_id: int | None = None
        self._ready = threading.Event()
        self._error: str | None = None
        self._registered = False

    def start(self) -> None:
        if sys.platform != "win32":
            raise RuntimeError("전역 단축키는 Windows에서만 사용할 수 있습니다.")

        parse_hotkey(self.spec)
        self._ready.clear()
        self._error = None
        self._thread = threading.Thread(target=self._run, daemon=True, name="global-hotkey")
        self._thread.start()
        if not self._ready.wait(timeout=2):
            raise RuntimeError("전역 단축키 등록이 시간 초과되었습니다.")
        if self._error:
            raise RuntimeError(self._error)

    def stop(self) -> None:
        thread_id = self._thread_id
        thread = self._thread
        if thread_id and sys.platform == "win32":
            ctypes.windll.user32.PostThreadMessageW(thread_id, WM_QUIT, 0, 0)
        if thread is not None:
            thread.join(timeout=1.5)
        self._thread = None
        self._thread_id = None
        self._registered = False

    def _run(self) -> None:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        self._thread_id = int(kernel32.GetCurrentThreadId())

        try:
            modifiers, virtual_key = parse_hotkey(self.spec)
        except ValueError as exc:
            self._error = str(exc)
            self._ready.set()
            return

        if not user32.RegisterHotKey(None, HOTKEY_ID, modifiers | MOD_NOREPEAT, virtual_key):
            self._error = f"단축키를 등록하지 못했습니다: {format_hotkey(self.spec)}"
            self._ready.set()
            return

        self._registered = True
        self._ready.set()

        message = MSG()
        try:
            while user32.GetMessageW(ctypes.byref(message), None, 0, 0) != 0:
                if message.message == WM_HOTKEY and int(message.wParam) == HOTKEY_ID:
                    try:
                        self.callback()
                    except Exception:
                        LOGGER.exception("Hotkey callback failed")
        finally:
            if self._registered:
                user32.UnregisterHotKey(None, HOTKEY_ID)
                self._registered = False
