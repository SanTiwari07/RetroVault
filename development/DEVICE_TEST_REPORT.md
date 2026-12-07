# Device Test Report — Xiaomi M2101K6I (Redmi Note 10 Pro Max)

All checks below ran directly against the physical Android 13 device connected over USB debugging (`M2101K6I`, Qualcomm SM7150 / Adreno 618, OpenGL ES 3.2, Vulkan 4198400, 5,569 MiB total RAM reported, 1080×2400 @ 440 dpi, `usbHost=true`, `displays=1` — no native DisplayPort Alt Mode).

## 1. 205-Game Multi-Console Launch & Framebuffer Audit

Executed via `python scripts/device_audit.py` + `python scripts/generate_audits.py` (`development/GAME_LIBRARY_AUDIT.csv`, `development/ARTWORK_AUDIT.csv`):

| Platform | Libretro Core | Verified / Total | Median P50 (ms) | Median P99 (ms) | Max P99 (ms) | Temp Range (°C) | Authentic Art |
|---|---|---|---|---|---|---|---|
| CHIP-8 / XO-CHIP | `jaxe` | 78 / 78 | 16.67 | 18.12 | 20.21 | 34.9–37.6 | 78 / 78 |
| Game Boy | `mgba` | 41 / 41 | 16.74 | 18.33 | 20.11 | 34.8–37.3 | 41 / 41 |
| Game Boy Color | `mgba` | 33 / 33 | 16.74 | 18.49 | 20.96 | 34.8–36.9 | 33 / 33 |
| Game Boy Advance | `mgba` | 27 / 27 | 16.74 | 18.51 | 20.77 | 36.3–37.1 | 27 / 27 |
| NES | `fceumm` | 14 / 14 | 16.64 | 18.36 | 19.80 | 36.6–37.3 | 14 / 14 |
| Sega Genesis | `picodrive` | 6 / 6 | 16.67 | 17.80 | 18.32 | 37.3–37.4 | 6 / 6 |
| Atari 2600 | `stella2014` | 3 / 3 | 16.69 | 18.18 | 19.52 | 37.4–37.4 | 3 / 3 |
| Sega Master System | `picodrive` | 2 / 2 | 16.67 | 18.13 | 18.52 | 37.4–37.4 | 2 / 2 |
| SNES | `snes9x2010` | 1 / 1 | 16.64 | 17.64 | 17.64 | — | 1 / 1 |
| **Total** | **6 Cores** | **205 / 205 (100%)** | **16.69** | **18.31** | **20.96** | **34.8–37.6** | **205 / 205 (100%)** |

- `DuplicatePNGs`: `0` (verified via Pillow active-viewport inspection after removing `Sega 2048` which rendered only a single green `"2"` sprite on `picodrive` without a grid).
- All `205` verified PNG screenshots are bundled inside the APK at `assets/art/<sha256>.png`.

## 2. 60-Second Calibration Benchmark (`tests/device_e2e.py --calibrate`)

- **Title:** `Super Tilt Bro.` (`NES`, `fceumm`, SHA-256 `cd5aa1cd...`)
- **Samples:** `3599` consecutive frame deltas (~60.0 s)
- **Observed FPS:** `60.10 FPS` (`60.1045`)
- **Frame Times:** P50 `16.64 ms`, P95 `16.82 ms`, P99 `17.44 ms`
- **Assigned Grade:** `Excellent`
- **Thermal / Battery State:** `36.6 °C`, `Thermal Status: 0`, persisted to `files/compatibility_profiles.json` and reflected live in `Device Center`.

## 3. End-to-End Subsystem Checks (`tests/device_e2e.py` + `console.py`)

| Check | Status | Observed Evidence |
|---|---|---|
| Console UI Tabs (`Shelf.kt`) | PASS | Captured [phone-home.png](../screenshots/phone-home.png), [phone-library.png](../screenshots/phone-library.png), [phone-classics.png](../screenshots/phone-classics.png), [phone-device.png](../screenshots/phone-device.png), [phone-settings.png](../screenshots/phone-settings.png), [phone-details.png](../screenshots/phone-details.png) — dark charcoal/orange theme, zero overlap/clipping |
| `PhonePad` QR Wi-Fi Mesh | PASS | Paired over Wi-Fi LAN (`http://192.168.1.3:<port>/pair` + PIN -> `HTTP/1.1 101 Web Socket Protocol Handshake` on `TooTallNate Java-WebSocket`), assigned `player 1`, 10-ping RTT **7.59 ms avg** (5.03 ms min, 16.71 ms max), simultaneous `d 3` + `d 4` + release sent cleanly; captured [phone-phonepad.png](../screenshots/phone-phonepad.png) |
| Gameplay + Save (`F5`) / Restore (`F8`) Across All 9 Consoles | PASS | Verified on `Super Tilt Bro.` (NES), `Gothicvania` (SNES), `Paper.io Genesis` (Genesis), `Juno First SMS` (SMS), `2048 (Atari 2600)` (Atari2600), `2048gb` (GB), `A Slime Travel` (GBC), `BeatBeast` (GBA), and `Into The GarlicScape` (CHIP-8); `state-v1` (plus `battery.sav` on GB/GBC/GBA/CHIP-8) created under `files/saves/` |
| `F11` HUD Overlay & `Escape` Exit | PASS | `KEYCODE_F11` (`141`) toggled HUD (`Super Tilt Bro. (NES) \| Save (F5) \| Load (F8) \| Exit (Esc)`) cleanly in [phone-gameplay-nes.png](../screenshots/phone-gameplay-nes.png) |
| Offline Childhood Memory Search (`CatalogSearch.kt`) | PASS | SQLite `FTS4` query `space` returned `6` matching games including description-matched `Galaxy Patrol` and `Europa rescue!` in [phone-search.png](../screenshots/phone-search.png) |
| Host Tooling (`console.py`) | PASS | `doctor`, `profile`, `sync`, and `backup --games` succeeded; `windows.ps1` AST parse `0` errors |

## 4. Known Untested / Hardware Boundaries

- Audio capture forwarding via `scrcpy` remains disabled by Android 13 / MIUI on `M2101K6I` (phone speakers remain the reliable audio output).
- Direct wired HDMI / DisplayPort Alt Mode could not be exercised because `M2101K6I` lacks hardware DisplayPort Alt Mode (`displays=1`); `scrcpy` USB mirroring is the primary TV/monitor bridge.
- Multi-controller physical Bluetooth/USB gamepad hotplug and sustained >30-minute thermal soak tests were not run in this session.
- Interactive Android SAF system folder picker UI & `.rvpassport` system share intent were exercised at the code/storage layer; manual UI file-picker confirmation on device requires human selection.
