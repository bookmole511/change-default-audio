# Windows Audio Device Switcher

Switch your Windows playback device without opening Sound settings. The app can change the default output and the communications output together, including with **Ctrl+Alt+A**.

Python is not required.

## Download

Open the [Releases page](https://github.com/bookmole511/change-default-audio/releases) and choose one of these files:

- [WindowsAudioDeviceSwitcher-Setup.exe](https://github.com/bookmole511/change-default-audio/releases/download/v1.2.0/WindowsAudioDeviceSwitcher-Setup.exe) — recommended installer
- [WindowsAudioDeviceSwitcher-portable.zip](https://github.com/bookmole511/change-default-audio/releases/download/v1.2.0/WindowsAudioDeviceSwitcher-portable.zip) — no installer

Needs Windows 10 or Windows 11.

Windows SmartScreen may say the app is unrecognized because it is unsigned. Click **More info**, then **Run anyway**.

## Install with Setup.exe

1. Download `WindowsAudioDeviceSwitcher-Setup.exe`.
2. Double-click the file and finish the setup wizard.
3. Open **Windows Audio Device Switcher** from the Start Menu.

If version 1.1.0 is already installed, run the new Setup.exe to upgrade that install in place.

Administrator rights are not required. The app installs for the current user in:

```text
%LOCALAPPDATA%\WindowsAudioDeviceSwitcher
```

## Use the portable ZIP

1. Download `WindowsAudioDeviceSwitcher-portable.zip`.
2. Extract it to a folder you can write to, such as Documents.
3. Double-click `WindowsAudioDeviceSwitcher.exe`.

Keep the extracted folder together. The `.exe` needs the other files next to it.

## Switch audio with Ctrl+Alt+A

After the app is running, press **Ctrl+Alt+A** to move to the next playback device.

That shortcut always sets the same device as both:

- the Windows default playback device
- the communications playback device used by apps such as Discord

The shortcut works even if the window is closed to the tray. After each switch, a short notification appears at the bottom-right of the screen with the new device name, then disappears on its own.

To choose which devices the shortcut cycles through:

1. Open the controller from the tray icon.
2. On the **Playback** tab, switch to `장비 등록`.
3. Double-click each device you want to use. Saved devices show `✓ Saved`.
4. Switch back to `장비 스위칭`.

If no playback devices are saved, the shortcut cycles through the devices currently connected.

Turn the shortcut off with the `단축키로 출력 전환` checkbox.

## Everyday use

- Closing the window hides the app. It keeps running in the tray.
- Use the tray icon to open the controller, pick a device, or choose **Exit**.
- Check `Windows 시작 시 자동 실행` if you want the app to start with Windows.
- On first launch, double-click devices to save the ones you actually use.

You can still set a selected device as Default, Communications, or Both from the window. Double-clicking a saved device sets Both.

## For developers

These steps are only needed if you want to run or build from source.

### Run from source

Python 3.10+ is required for this path.

```powershell
py -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
py main.py
```

### Build the installer

On Windows, install [Inno Setup 6](https://jrsoftware.org/isinfo.php), then run:

```powershell
.\scripts\build_windows.ps1
```

The script writes:

- `installer\Output\WindowsAudioDeviceSwitcher-Setup.exe`
- `dist\WindowsAudioDeviceSwitcher-portable.zip`

### Optional SoundVolumeView fallback

The app normally switches devices directly. If that fails on your PC, download `SoundVolumeView.exe` from NirSoft and place it next to the installed or portable `.exe`.

## License

MIT License. See [LICENSE](LICENSE).
