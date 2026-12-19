# Windows Audio Device Switcher

A standalone Windows desktop app for switching default playback and recording audio devices.

**Motivation**

I frequently switch between multiple audio devices (headsets, earphones, speakers, etc.) and found it inconvenient to change the default devices in Discord and other applications every time. This tool was created to make switching default playback and recording devices quick and seamless.

## Features

- Playback and Recording tabs
- Set a device as:
  - Default
  - Communications
  - Both
- Global keyboard shortcut `Ctrl+Alt+A` cycles the playback output
  - Works while the controller is hidden in the tray
  - Always sets **Default and Communications together** (`Both`)
  - Cycles saved playback devices when any are registered; otherwise cycles active playback devices
  - Can be turned off with the `단축키로 출력 전환` checkbox
  - The shortcut can be changed in `config.json` with `hotkey` (for example `"ctrl+alt+a"`)
- Saved/preferred device system
- First launch automatically shows all devices when no saved devices exist
- `장비 등록` / `장비 스위칭` mode per tab
- In `장비 등록` mode:
  - The right column shows `Saved`
  - Double-click toggles whether a device is saved
  - Saved devices are shown as `✓ Saved`
- In `장비 스위칭` mode:
  - The right column shows the current role
  - Double-click sets `Both`
  - On the Playback tab, `Ctrl+Alt+A` also sets the next device as `Both`
- System tray menu:
  - `Open Controller`
  - `Both`
  - `Communication`
  - `Default`
  - `Exit`
- Closing the controller window hides it instead of exiting the app
- Tray `Exit` fully quits the app
- Optional Windows startup registration
- Korean device names and Korean UI status messages
- Windows 10 / 11 support without administrator rights where possible

## Requirements

- Windows 10 or Windows 11
- Audio devices supported by Windows Core Audio

Python is not required for the normal install.

## Install

The default install does not use Python, `pip`, or a terminal.

1. Open the [GitHub Releases page](https://github.com/bookmole511/change-default-audio/releases).
2. Download [`WindowsAudioDeviceSwitcher-Setup.exe`](https://github.com/bookmole511/change-default-audio/releases/download/v1.1.0/WindowsAudioDeviceSwitcher-Setup.exe).
3. Double-click the installer and finish the setup wizard.
4. Start **Windows Audio Device Switcher** from the Start Menu.

The installer does not need administrator rights. It installs for the current user under:

```text
%LOCALAPPDATA%\WindowsAudioDeviceSwitcher
```

Windows SmartScreen may warn that the app is unsigned. Choose **More info**, then **Run anyway**.

### Portable ZIP

If you prefer not to run an installer:

1. Download [`WindowsAudioDeviceSwitcher-portable.zip`](https://github.com/bookmole511/change-default-audio/releases/download/v1.1.0/WindowsAudioDeviceSwitcher-portable.zip) from the same [Releases page](https://github.com/bookmole511/change-default-audio/releases).
2. Extract the ZIP to a folder you can write to.
3. Double-click `WindowsAudioDeviceSwitcher.exe`.

## Run From Source

This path is optional and intended for development.

```powershell
py -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
py main.py
```

Python 3.10+ is required only for this source path.

## Keyboard Shortcut

The default shortcut is:

```text
Ctrl+Alt+A
```

Pressing it switches the audio **output** location. The selected playback device is applied as both:

- Default playback device
- Communications playback device

That keeps Discord and other voice apps on the same output as Windows default playback.

The shortcut is global, so it still works when the controller window is hidden. If saved playback devices exist, the shortcut cycles those devices in saved order. If none are saved, it cycles the currently active playback devices.

Use the `단축키로 출력 전환` checkbox to enable or disable the shortcut. To use a different combination, edit `config.json`:

```json
{
  "hotkey_enabled": true,
  "hotkey": "ctrl+alt+a"
}
```

Supported modifiers are `ctrl`, `alt`, `shift`, and `win`. The key can be a letter, digit, or `f1`–`f12`.

## Startup Behavior

The app has a `Windows 시작 시 자동 실행` checkbox.

When enabled, the app registers itself in:

```text
HKCU\Software\Microsoft\Windows\CurrentVersion\Run
```

Startup launches the app with:

```text
--minimized
```

That means:

- Normal launch: controller window opens and tray icon stays active
- Windows startup launch: controller window stays hidden and only the tray icon appears
- Window close button: hides the controller
- Tray `Open Controller`: shows the controller again
- Tray `Exit`: fully exits

## SoundVolumeView Fallback

The primary switching path uses `pycaw` and `comtypes`.

`SoundVolumeView.exe` is optional. The app can run without it if direct COM switching works on your system.

To enable fallback switching:

1. Download `SoundVolumeView.exe` from NirSoft.
2. Place `SoundVolumeView.exe` next to `main.py`, the portable `.exe`, or the installed `WindowsAudioDeviceSwitcher.exe`.
3. Run the app normally.

`SoundVolumeView.exe` is ignored by git because it is a third-party binary.

## Build The Windows Installer

Maintainers can build the installer on Windows. Install [Inno Setup 6](https://jrsoftware.org/isinfo.php), then run:

```powershell
.\scripts\build_windows.ps1
```

That script installs the Python build dependencies, creates the no-Python executable, writes `dist\WindowsAudioDeviceSwitcher-portable.zip`, and builds `installer\Output\WindowsAudioDeviceSwitcher-Setup.exe`.

Published downloads are on the [GitHub Releases page](https://github.com/bookmole511/change-default-audio/releases). Pushing a version tag such as `v1.1.0` can rebuild and attach both files to a GitHub Release.

Optional: bundle `SoundVolumeView.exe` by placing it next to the built executable after the build.

## Files

- `main.py` - application entry point
- `ui.py` - CustomTkinter/Tkinter UI and tray menu
- `device_manager.py` - Windows audio device enumeration and switching
- `config.py` - config, preferred-device persistence, and startup registration
- `hotkey.py` - global keyboard shortcut registration
- `output_cycle.py` - next playback device selection for the shortcut
- `WindowsAudioDeviceSwitcher.spec` - PyInstaller build for the no-Python executable
- `installer/WindowsAudioDeviceSwitcher.iss` - double-click Windows installer
- `scripts/build_windows.ps1` - Windows build script for the installer and portable ZIP
- `requirements.txt` - Python dependencies

## Local Files

The following files are local runtime/build artifacts and are ignored by git:

- `.venv/`
- `config.json`
- `audio_switcher.log`
- `SoundVolumeView.exe`
- `build/`
- `dist/`
- `installer/Output/`

## License

MIT License. See [LICENSE](LICENSE).
