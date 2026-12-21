"""Bottom-right on-screen notification for playback output changes."""

from __future__ import annotations

import ctypes
import logging
import sys
from typing import Any


LOGGER = logging.getLogger(__name__)

TOAST_DURATION_MS = 3000
TOAST_MARGIN = 16
TOAST_WIDTH = 340
TOAST_HEIGHT = 92
TOAST_TITLE = "Playback output"
SPI_GETWORKAREA = 0x0030
GWL_EXSTYLE = -20
WS_EX_NOACTIVATE = 0x08000000
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_TOPMOST = 0x00000008


class RECT(ctypes.Structure):
    _fields_ = [
        ("left", ctypes.c_long),
        ("top", ctypes.c_long),
        ("right", ctypes.c_long),
        ("bottom", ctypes.c_long),
    ]


def toast_title() -> str:
    return TOAST_TITLE


def toast_device_text(device_name: str) -> str:
    """Return the device name shown in the notification."""

    name = device_name.strip()
    return name or "Unknown device"


def toast_detail_text() -> str:
    return "Default + Communications"


def bottom_right_position(
    work_left: int,
    work_top: int,
    work_right: int,
    work_bottom: int,
    width: int = TOAST_WIDTH,
    height: int = TOAST_HEIGHT,
    margin: int = TOAST_MARGIN,
) -> tuple[int, int]:
    """Return the top-left corner that keeps the toast in the bottom-right of the work area."""

    x = work_right - width - margin
    y = work_bottom - height - margin
    x = max(work_left + margin, x)
    y = max(work_top + margin, y)
    return x, y


def windows_work_area() -> tuple[int, int, int, int] | None:
    """Return the Windows work area, excluding the taskbar, when available."""

    if sys.platform != "win32":
        return None
    rect = RECT()
    try:
        ok = ctypes.windll.user32.SystemParametersInfoW(SPI_GETWORKAREA, 0, ctypes.byref(rect), 0)
    except Exception:
        LOGGER.debug("Could not read Windows work area", exc_info=True)
        return None
    if not ok:
        return None
    return int(rect.left), int(rect.top), int(rect.right), int(rect.bottom)


class ToastNotifier:
    """Show a short-lived bottom-right toast that works while the controller is hidden."""

    def __init__(self, root: Any, duration_ms: int = TOAST_DURATION_MS) -> None:
        self.root = root
        self.duration_ms = duration_ms
        self._window: Any | None = None
        self._hide_after_id: str | None = None
        self._title_label: Any | None = None
        self._device_label: Any | None = None
        self._detail_label: Any | None = None

    def show_device(self, device_name: str) -> None:
        """Show or refresh the toast with the newly selected playback device."""

        try:
            self._ensure_window()
            if self._device_label is not None:
                self._device_label.configure(text=toast_device_text(device_name))
            self._place_window()
            self._show_window()
            self._schedule_hide()
        except Exception:
            LOGGER.exception("Failed to show output-switch notification")

    def close(self) -> None:
        self._cancel_hide()
        window = self._window
        self._window = None
        self._title_label = None
        self._device_label = None
        self._detail_label = None
        if window is None:
            return
        try:
            window.destroy()
        except Exception:
            LOGGER.debug("Toast window already closed", exc_info=True)

    def _ensure_window(self) -> None:
        if self._window is not None:
            return

        import tkinter as tk

        window = tk.Toplevel(self.root)
        window.withdraw()
        window.overrideredirect(True)
        window.attributes("-topmost", True)
        window.configure(bg="#171A21")
        try:
            window.attributes("-toolwindow", True)
        except tk.TclError:
            pass

        frame = tk.Frame(window, bg="#171A21", highlightbackground="#2D5F8B", highlightthickness=1)
        frame.pack(fill="both", expand=True)

        self._title_label = tk.Label(
            frame,
            text=toast_title(),
            bg="#171A21",
            fg="#AAB2BD",
            font=("Segoe UI", 9),
            anchor="w",
        )
        self._title_label.pack(fill="x", padx=14, pady=(10, 0))

        self._device_label = tk.Label(
            frame,
            text="",
            bg="#171A21",
            fg="#F5F7FA",
            font=("Segoe UI", 12, "bold"),
            anchor="w",
            wraplength=TOAST_WIDTH - 28,
            justify="left",
        )
        self._device_label.pack(fill="x", padx=14, pady=(2, 0))

        self._detail_label = tk.Label(
            frame,
            text=toast_detail_text(),
            bg="#171A21",
            fg="#00CC00",
            font=("Segoe UI", 9),
            anchor="w",
        )
        self._detail_label.pack(fill="x", padx=14, pady=(2, 10))

        self._window = window

    def _place_window(self) -> None:
        window = self._window
        if window is None:
            return

        window.update_idletasks()
        width = max(TOAST_WIDTH, window.winfo_reqwidth())
        height = max(TOAST_HEIGHT, window.winfo_reqheight())
        work_area = windows_work_area()
        if work_area is None:
            work_area = (0, 0, int(window.winfo_screenwidth()), int(window.winfo_screenheight()))
        x, y = bottom_right_position(*work_area, width=width, height=height)
        window.geometry(f"{width}x{height}+{x}+{y}")

    def _show_window(self) -> None:
        window = self._window
        if window is None:
            return
        window.deiconify()
        window.lift()
        window.attributes("-topmost", True)
        self._apply_no_activate(window)

    def _apply_no_activate(self, window: Any) -> None:
        if sys.platform != "win32":
            return
        try:
            hwnd = int(window.winfo_id())
            user32 = ctypes.windll.user32
            style = int(user32.GetWindowLongW(hwnd, GWL_EXSTYLE))
            user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW | WS_EX_TOPMOST)
        except Exception:
            LOGGER.debug("Could not mark toast as non-activating", exc_info=True)

    def _schedule_hide(self) -> None:
        self._cancel_hide()
        self._hide_after_id = self.root.after(self.duration_ms, self._hide)

    def _cancel_hide(self) -> None:
        if self._hide_after_id is None:
            return
        try:
            self.root.after_cancel(self._hide_after_id)
        except Exception:
            LOGGER.debug("Could not cancel toast timer", exc_info=True)
        self._hide_after_id = None

    def _hide(self) -> None:
        self._hide_after_id = None
        window = self._window
        if window is None:
            return
        try:
            window.withdraw()
        except Exception:
            LOGGER.debug("Could not hide toast", exc_info=True)
