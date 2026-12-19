"""Configuration persistence for Windows Audio Device Switcher."""

from __future__ import annotations

import json
import logging
import os
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from hotkey import DEFAULT_HOTKEY, normalize_hotkey, parse_hotkey

if sys.platform == "win32":
    import winreg
else:  # pragma: no cover - app is Windows-only, this keeps imports safe.
    winreg = None  # type: ignore[assignment]


APP_DIR = Path(__file__).resolve().parent
STARTUP_REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
STARTUP_REG_NAME = "WindowsAudioDeviceSwitcher"
APP_DATA_DIR_NAME = "WindowsAudioDeviceSwitcher"
BUILT_EXE_PATH = APP_DIR / "dist" / "WindowsAudioDeviceSwitcher" / "WindowsAudioDeviceSwitcher.exe"


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def executable_dir() -> Path:
    """Return the folder that contains the running app or source files."""

    if is_frozen():
        return Path(sys.executable).resolve().parent
    return APP_DIR


def user_data_dir() -> Path:
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        return Path(local_app_data) / APP_DATA_DIR_NAME
    return Path.home() / APP_DATA_DIR_NAME


def directory_is_writable(path: Path) -> bool:
    try:
        path.mkdir(parents=True, exist_ok=True)
        probe = path / ".write_test"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        return True
    except OSError:
        return False


def resolve_data_dir(
    *,
    frozen: bool | None = None,
    exe_dir: Path | None = None,
    source_dir: Path | None = None,
    fallback_dir: Path | None = None,
) -> Path:
    """Choose a writable folder for config.json and logs.

    Source checkouts keep files next to the project. Installed or portable
    builds write next to the executable when that folder is writable, and
    otherwise use the per-user AppData folder.
    """

    frozen = is_frozen() if frozen is None else frozen
    source_dir = APP_DIR if source_dir is None else source_dir
    if not frozen:
        return source_dir

    exe_dir = executable_dir() if exe_dir is None else exe_dir
    if directory_is_writable(exe_dir):
        return exe_dir

    fallback_dir = user_data_dir() if fallback_dir is None else fallback_dir
    fallback_dir.mkdir(parents=True, exist_ok=True)
    return fallback_dir


DATA_DIR = resolve_data_dir()
CONFIG_PATH = DATA_DIR / "config.json"
LOG_PATH = DATA_DIR / "audio_switcher.log"


@dataclass(slots=True)
class WindowState:
    width: int = 900
    height: int = 620
    x: int | None = None
    y: int | None = None


@dataclass(slots=True)
class PreferredDevice:
    """A saved endpoint using SoundVolumeView's command-line friendly ID plus display name."""

    id: str
    name: str


@dataclass(slots=True)
class AppConfig:
    window: WindowState = field(default_factory=WindowState)
    start_with_windows: bool = True
    preferred_playback: list[PreferredDevice] = field(default_factory=list)
    preferred_recording: list[PreferredDevice] = field(default_factory=list)
    sound_volume_view_path: str = "SoundVolumeView.exe"
    hotkey_enabled: bool = True
    hotkey: str = DEFAULT_HOTKEY


def setup_logging() -> None:
    """Configure file logging once for the whole application."""

    logging.basicConfig(
        filename=LOG_PATH,
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        encoding="utf-8",
    )
    # pycaw can emit noisy non-fatal property warnings while enumerating devices.
    logging.getLogger("pycaw").setLevel(logging.ERROR)


def _coerce_window(data: dict[str, Any]) -> WindowState:
    return WindowState(
        width=int(data.get("width", 900)),
        height=int(data.get("height", 620)),
        x=data.get("x"),
        y=data.get("y"),
    )


def _coerce_preferred(value: Any) -> PreferredDevice | None:
    if isinstance(value, dict):
        device_id = str(value.get("id", "")).strip()
        name = str(value.get("name", "")).strip() or device_id
        return PreferredDevice(device_id, name) if device_id else None
    if isinstance(value, str) and value.strip():
        return PreferredDevice(value.strip(), value.strip())
    return None


def _coerce_hotkey(value: Any) -> str:
    spec = normalize_hotkey(str(value or DEFAULT_HOTKEY))
    try:
        parse_hotkey(spec)
    except ValueError:
        logging.warning("Invalid hotkey %r; using default %s", value, DEFAULT_HOTKEY)
        return DEFAULT_HOTKEY
    return spec


def _coerce_preferred_list(value: Any) -> list[PreferredDevice]:
    if not isinstance(value, list):
        return []

    devices: list[PreferredDevice] = []
    seen: set[str] = set()
    for item in value:
        device = _coerce_preferred(item)
        if device and device.id not in seen:
            devices.append(device)
            seen.add(device.id)
    return devices


def load_config() -> AppConfig:
    """Load config.json, returning defaults if the file is missing or invalid."""

    if not CONFIG_PATH.exists():
        return AppConfig()

    try:
        raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        config = AppConfig(
            window=_coerce_window(raw.get("window", {})),
            start_with_windows=bool(raw.get("start_with_windows", True)),
            preferred_playback=_coerce_preferred_list(raw.get("preferred_playback", [])),
            preferred_recording=_coerce_preferred_list(raw.get("preferred_recording", [])),
            sound_volume_view_path=str(raw.get("sound_volume_view_path", "SoundVolumeView.exe")),
            hotkey_enabled=bool(raw.get("hotkey_enabled", True)),
            hotkey=_coerce_hotkey(raw.get("hotkey", DEFAULT_HOTKEY)),
        )
        return config
    except Exception:
        logging.exception("Failed to load config; using defaults")
        return AppConfig()


def save_config(config: AppConfig) -> None:
    """Persist application configuration using UTF-8 for Korean device names."""

    payload = asdict(config)
    CONFIG_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def preferred_devices(config: AppConfig, kind_value: str) -> list[PreferredDevice]:
    return config.preferred_playback if kind_value == "playback" else config.preferred_recording


def upsert_preferred_device(config: AppConfig, kind_value: str, device_id: str, name: str) -> PreferredDevice:
    """Insert or update a preferred device while preserving user-friendly names."""

    target = preferred_devices(config, kind_value)
    for index, existing in enumerate(target):
        if existing.id == device_id:
            target[index] = PreferredDevice(device_id, name)
            return target[index]

    preferred = PreferredDevice(device_id, name)
    target.append(preferred)
    return preferred


def remove_preferred_device(config: AppConfig, kind_value: str, device_id: str) -> bool:
    """Remove a preferred device by endpoint ID."""

    target = preferred_devices(config, kind_value)
    original_count = len(target)
    target[:] = [device for device in target if device.id != device_id]
    return len(target) != original_count


def has_preferred_devices(config: AppConfig, kind_value: str | None = None) -> bool:
    if kind_value:
        return bool(preferred_devices(config, kind_value))
    return bool(config.preferred_playback or config.preferred_recording)


def is_preferred_device(config: AppConfig, kind_value: str, device_id: str) -> bool:
    return any(device.id == device_id for device in preferred_devices(config, kind_value))


def startup_command() -> str:
    """Return the command registered in HKCU Run."""

    if getattr(sys, "frozen", False):
        return f'"{sys.executable}" --minimized'
    if BUILT_EXE_PATH.exists():
        return f'"{BUILT_EXE_PATH}" --minimized'
    return f'"{sys.executable}" "{APP_DIR / "main.py"}" --minimized'


def set_startup_enabled(enabled: bool) -> None:
    """Add or remove this app from HKCU Windows startup."""

    if winreg is None:
        raise RuntimeError("Windows startup registration is supported on Windows only.")

    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, STARTUP_REG_PATH, 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            winreg.SetValueEx(key, STARTUP_REG_NAME, 0, winreg.REG_SZ, startup_command())
        else:
            try:
                winreg.DeleteValue(key, STARTUP_REG_NAME)
            except FileNotFoundError:
                pass


def is_startup_enabled() -> bool:
    if winreg is None:
        return False

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, STARTUP_REG_PATH, 0, winreg.KEY_READ) as key:
            winreg.QueryValueEx(key, STARTUP_REG_NAME)
            return True
    except FileNotFoundError:
        return False
    except OSError:
        logging.exception("Failed to read startup registration")
        return False


def current_startup_command() -> str | None:
    if winreg is None:
        return None

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, STARTUP_REG_PATH, 0, winreg.KEY_READ) as key:
            value, _value_type = winreg.QueryValueEx(key, STARTUP_REG_NAME)
            return str(value)
    except FileNotFoundError:
        return None
    except OSError:
        logging.exception("Failed to read startup command")
        return None
