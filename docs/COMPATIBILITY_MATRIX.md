# Compatibility Matrix (v0.3.0)

| Environment / System | Status | Observed Details |
|---|---|---|
| Xiaomi `M2101K6I` (Redmi Note 10 Pro Max), Android 13 (API 33), `SM7150` / Adreno 618 | **Verified** | Native 10-console Libretro host (`250/250` launches, `60.11 FPS` calibration `Excellent`, 8-min soak `0` crashes `<=35.3 C` / `148.9 MiB` PSS), 4-player concurrent `PhonePad` (`6.42 ms` avg RTT), USB `scrcpy` keyboard/mouse, `F5`/`F8` saves, `F11` HUD, `ThermalGuard` |
| PlayStation 1 (`pcsx_rearmed`, 3D homebrew & PS1 binaries) | **Verified** | Benchmarked `Tetrade PSX` (`1.50 MiB` raw, P50 `16.67 ms`, P99 `19.23 ms`, `battery.sav` + `pcsx-card2.mcd` + `state-v1`); `LIMIT = 64 MiB` supports single-file `.pbp`/`.chd`/`.bin` |
| Windows 11 x64 host + Chrome `JSNES` fallback | **Verified** | `Setup.bat`, `Play.bat`, `GameDoctor.bat`, `Backup.bat`, `ImportGames.bat`, automated `11/11` unit tests, Edge Playwright browser shelf QA |
| Windows 10 x64 host | Compatible (not run this build) | Targets the identical Python 3.12.10 / PowerShell / `scrcpy 5.0.1` / ADB pipeline |
| Signed Release APKs (`Core-arm64` & `Complete`) | **Verified (On-Device)** | Installed cleanly on `M2101K6I`: `Core-arm64` (`424 ms` cold start, `60.3 MiB` PSS, `4.43 ms` PhonePad RTT) & in-place `-r` upgrade to `Complete` (`482 ms` cold start, `64.8 MiB` PSS, `4.56 ms` PhonePad RTT, save states preserved, offline mode verified) |
| Phone with DisplayPort Alt Mode / USB-C HDMI | Supported via Android secondary display detection (`NOT TESTED` physically) | `Vault.kt` probes `DisplayManager`; `M2101K6I` USB-C lacks DP Alt Mode (`displays=1`), so USB `scrcpy` mirroring is used instead |
| PC audio forwarding over USB `scrcpy 5.0.1` on MIUI / Android 13 | **Unsupported by Handset Policy** | `--audio-source=playback`, `output`, and `mic` all failed on `M2101K6I` (`registerAudioPolicy failed`); audio outputs cleanly on phone speaker, wired 3.5mm jack, or Bluetooth |
| Nintendo DS (`melonds`) & Nintendo 64 (`mupen64plus_next_gles3`) | **Evaluated & Excluded** | Tested directly on `M2101K6I`: `melonds` rendered blank frames without proprietary BIOS (`242 MiB` PSS); `mupen64plus_next_gles3` rendered `0` frames in `LibretroDroid` GLES3 handshake |
| Physical Bluetooth / USB OTG Gamepads & Multi-Phone Physical Hardware | **NOT TESTED** | Core `LibretroDroid` `KeyEvent` bindings exist; physical BT/OTG controller and physical 2nd/3rd handset tests remain pending hardware |

ROM extension checks in `Storage.kt` and `vault.py` verify container/header signatures (`NES\x1a`, Game Boy Nintendo logo bytes, GBA `0x96`, Sega/SNES/Atari sizes, PS1 `.pbp`/`.chd`/`.cue` bounds, CHIP-8 bounds) before staging; commercial titles are only playable when user-supplied from legally owned backups.
