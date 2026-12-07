# Verification & Benchmark Report (v0.3.0)

All real-device tests below ran directly on a physical **Xiaomi `M2101K6I`** (Redmi Note 10 Pro Max, Android 13 SDK 33, Qualcomm `SM7150`, Adreno 618 OpenGL ES 3.2, Vulkan 4198400, 5,569 MiB total RAM, `displays=1`, `usbHost=true`) paired with a Windows 11 x64 host toolchain.

---

## 1. Test Summary Overview

| Category | Status | Verified Result & Evidence |
|---|---|---|
| **10-Console Native Library Launch (`device_audit.py`)** | **PASS** | **250 / 250** games rendered >200 frames (`16.67 ms` median P50, `18.27 ms` median P99, range `17.32-20.96 ms`, battery `34.3-37.6 C`, `Thermal Status: 0`) |
| **Artwork Authenticity & Provenance (`generate_audits.py`)** | **PASS** | **250 / 250** active-viewport validated (`149` developer title art, `81` `PixelCopy` captures, `20` official covers), **0 duplicate PNGs**, WebP-bundled in `Complete` APK |
| **10-Console Gameplay, Save/Restore & HUD (`device_e2e.py`)** | **PASS** | All **10 / 10 consoles** verified live input + `F5`/`F8` `state-v1` + `battery.sav` + PS1 `pcsx-card2.mcd` + `F11` HUD overlay (`phone-gameplay-nes.png`, `phone-gameplay-ps1.png`) |
| **60-Second Frame-Time Calibration (`device_e2e.py --calibrate`)** | **PASS** | `Super Tilt Bro.` (`NES`, `fceumm`): `3599` samples, **60.11 FPS**, P50 `16.64 ms`, P95 `16.82 ms`, P99 `17.36 ms`, grade **`Excellent`**, `35.3 C` |
| **Sustained 8-Minute Gameplay Soak (`tests/soak_test.py 8`)** | **PASS** | `498.1 s` continuous play across `NES` -> `SNES` -> `SegaGenesis` -> `PlayStation1`: **0 crashes**, max battery **`35.3 C`** (`Thermal Status: 0`), max PSS **`148.9 MiB`** |
| **4-Player Concurrent `PhonePad` & Security (`device_e2e.py`)** | **PASS** | **4 concurrent WebSocket clients** (`80` `ping:<seq>` probes): **6.42 ms** avg RTT (`7.82 ms` P95, `8.20 ms` P99, `0.74 ms` jitter); 5th player `409`, bad token `1008`, bad opcode `1008`, brute-force `429` |
| **Signed R8 Release APKs (`Core-arm64` & `Complete`)** | **PASS (ON-DEVICE)** | `Core-arm64`: **`6,822,803 B`** (`424 ms` cold start, `60.3 MiB` idle PSS); `Complete`: **`103,827,780 B`** (`482 ms` cold start, `64.8 MiB` idle PSS); `apksigner verify` OK; on-screen touch controller (`D-Pad`, `START`, `SELECT`, `MENU`, `A/B/X/Y`, `L/R` with 75 ms hold latch) verified entering live gameplay |
| **In-Place `Core -> Complete` Upgrade & Offline Mode** | **PASS (ON-DEVICE)** | `adb install -r` preserved `F5` save state (`RESUME` on `31 in 1 Real Game`); PS1 `Tetrade PSX` (`F5`/`F11` HUD/`RESUME`) & `PhonePad` (`4.43-4.56 ms` RTT) verified; 100% offline launch verified |
| **Windows Automated Tests & Packaging** | **PASS** | `python -m unittest discover -s tests -v` (`11/11`), `python tests/browser_review.py` (`PASS`), `console.py doctor`, backup `restore`, `windows.ps1` AST (`0` errors) |
| **`scrcpy 5.0.1` Audio Forwarding on MIUI 13** | **UNSUPPORTED (OEM Policy)** | `--audio-source=playback`, `output`, and `mic` all failed on `M2101K6I` (`registerAudioPolicy failed`); phone speaker / 3.5mm jack / BT audio work reliably |
| **Hardware Absent / Physical Peripherals** | **NOT TESTED** | `M2101K6I` lacks DisplayPort Alt Mode (`displays=1`); physical BT/OTG gamepads & multi-handset 2nd/3rd phones untested physically |

---

## 2. Per-Console Benchmark Table (`development/GAME_LIBRARY_AUDIT.csv`)

| Platform | Libretro Core | Verified / Total | Median P50 (ms) | Median P99 (ms) | Max P99 (ms) | Battery Temp (°C) |
|---|---|---|---|---|---|---|
| `CHIP-8` | `jaxe` | 78 / 78 | 16.67 | 18.12 | 20.21 | 34.9-37.6 |
| `GameBoy` | `mgba` | 41 / 41 | 16.74 | 18.33 | 20.11 | 34.8-37.3 |
| `NES` | `fceumm` | 37 / 37 | 16.64 | 18.27 | 20.88 | 34.3-37.3 |
| `GameBoyAdvance` | `mgba` | 35 / 35 | 16.74 | 18.11 | 20.77 | 35.7-37.1 |
| `GameBoyColor` | `mgba` | 33 / 33 | 16.74 | 18.49 | 20.96 | 34.8-36.9 |
| `SegaGenesis` | `picodrive` | 11 / 11 | 16.67 | 17.77 | 18.86 | 35.3-37.4 |
| `SegaMasterSystem` | `picodrive` | 8 / 8 | 16.67 | 18.12 | 18.52 | 35.5-37.4 |
| `Atari2600` | `stella2014` | 4 / 4 | 16.69 | 18.26 | 19.52 | 35.9-37.4 |
| `SNES` | `snes9x2010` | 2 / 2 | 16.64 | 18.71 | 19.78 | 35.3 |
| `PlayStation1` | `pcsx_rearmed` | 1 / 1 | 16.67 | 19.23 | 19.23 | 35.9 |
| **Total** | **7 Cores** | **250 / 250 (100%)** | **16.67** | **18.27** | **20.96** | **34.3-37.6** |

---

## 3. Core Expansion Evaluation (`M2101K6I`)

| Candidate Core | Test ROM | Result | Decision |
|---|---|---|---|
| **PlayStation 1 (`pcsx_rearmed`)** | `Tetrade PSX` (`1.50 MiB` raw) | **PASS** (`281` frames, `16.66 ms` P50, `20.72 ms` P99, `131 MiB` PSS, full-color render) | **Bundled** (`arm64-v8a` & `armeabi-v7a`) |
| **Nintendo DS (`melonds`)** | `DinoDS` / `Skyjo NDS` | Rendered `284` frames (`242 MiB` PSS), **blank screen** without proprietary BIOS | **Excluded** |
| **Nintendo 64 (`mupen64plus_next_gles3`)** | `Driving Strikers 64` | **`0` rendered frames** in `LibretroDroid` GLES3 handshake | **Excluded** |

---

## 4. Sustained 8-Minute Soak Progression (`tests/soak_test.py 8`)

| Elapsed | Platform | Game | Battery (°C) | Thermal Status | PSS (KiB) | RSS (KiB) | Alive |
|---|---|---|---|---|---|---|---|
| 64.0 s | NES | Super Tilt Bro. | 35.1 | `0` | 118,865 | 226,332 | Yes |
| 123.7 s | NES | Super Tilt Bro. | 35.2 | `0` | 135,073 | 243,196 | Yes |
| 188.4 s | SNES | Gothicvania | 35.2 | `0` | 123,207 | 226,400 | Yes |
| 248.4 s | SNES | Gothicvania | 35.2 | `0` | 129,460 | 233,328 | Yes |
| 313.2 s | SegaGenesis | Paper.io Genesis | 35.2 | `0` | 112,973 | 216,220 | Yes |
| 372.9 s | SegaGenesis | Paper.io Genesis | 35.2 | `0` | 119,263 | 223,116 | Yes |
| 437.6 s | PlayStation1 | Tetrade PSX | 35.3 | `0` | 136,422 | 239,712 | Yes |
| 497.3 s | PlayStation1 | Tetrade PSX | 35.3 | `0` | 152,511 | 256,524 | Yes |

---

## 5. Release Variant Size Comparison

| Artifact | Edition Scope | ABIs | Build Mode | File Size | Cold Start / Idle RAM |
|---|---|---|---|---|---|
| `RetroVault-v0.2.0-android-debug.apk` | 205 games / 9 consoles (PNG) | `arm64-v8a`, `armeabi-v7a` | Debug | 105,340,592 B (100.46 MiB) | — |
| **`RetroVault-v0.3.0-Core-arm64-release.apk`** | 9 starter + 10-console engine + 150 ref | `arm64-v8a` | R8 + ShrinkResources (Signed) | **6,822,803 B (6.51 MiB)** | `424 ms` / `60.3 MiB` PSS |
| **`RetroVault-v0.3.0-Complete-release.apk`** | 250 games / 10 consoles + 250 WebP + 150 ref | `arm64-v8a`, `armeabi-v7a` | R8 + ShrinkResources (Signed) | **103,827,780 B (99.02 MiB)** | `482 ms` / `64.8 MiB` PSS |

---

## 6. Reproducing Verification Locally

- Unit tests (incl. Mario/Contra franchise auto-match & PS1 import): `python -m unittest discover -s tests -v`
- Desktop Chrome UI QA: `python tests/browser_review.py`
- Connected-phone E2E + 4P PhonePad + screenshots (debug APK): `python tests/device_e2e.py` (`--calibrate` for 60s benchmark)
- Sustained thermal soak: `python tests/soak_test.py 8`
- Full catalog audit & artwork CSVs: `python scripts/device_audit.py && python scripts/generate_audits.py`
