# Compatibility Matrix

| Environment | Status | Observed Details |
|---|---|---|
| Xiaomi `M2101K6I` (Redmi Note 10 Pro Max), Android 13 (API 33), `SM7150` / Adreno 618 | **Verified** | Native 9-console Libretro host (`205/205` launches, `60.10 FPS` calibration `Excellent`), live `PhonePad` Wi-Fi controller (`7.59 ms` avg RTT), USB `scrcpy` video + keyboard/mouse, `F5`/`F8` saves, `F11` HUD, `ThermalGuard` |
| Windows 11 x64 host + Chrome `JSNES` fallback | **Verified** | `Setup.bat`, `Play.bat`, `GameDoctor.bat`, `Backup.bat`, `ImportGames.bat`, automated `10/10` unit tests, Edge Playwright browser shelf QA |
| Windows 10 x64 host | Compatible (untested this build) | Same Python/PowerShell/`scrcpy`/ADB toolchain targeted |
| Phone with DisplayPort Alt Mode / USB-C HDMI | Supported via Android secondary display detection | `Vault.kt` probes `DisplayManager` & renders cleanly; physical Alt Mode cable test pending compatible handset |
| Audio capture over USB `scrcpy` on MIUI / Android 13 | Unsupported by handset policy | Android/MIUI rejects playback capture on `M2101K6I`; audio stays on the phone or wired/BT headset by default |
| Multi-controller physical BT/USB pads & N64/PS1/3D systems | Pending future milestone | Current release scopes and tests the 9 verified 2D/chip-8/16-bit consoles (`fceumm`, `snes9x2010`, `picodrive`, `stella2014`, `mgba`, `jaxe`) |

ROM extension checks in `Storage.kt` and `vault.py` verify container/header signatures (`NES\x1a`, Game Boy Nintendo logo bytes, GBA `0x96`, Sega/SNES/Atari sizes, CHIP-8 bounds) before staging; commercial titles are only playable when user-supplied from legally owned backups.
