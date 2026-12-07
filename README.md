<div align="center">

![RetroVault — Reconnect. Replay. Relive.](assets/banner.svg)

# RetroVault

**Turn a spare Android phone into an offline, zero-root, 10-console retro gaming station.**

Play handheld with built-in multi-touch controls, mirror to a Windows monitor over USB with keyboard forwarding, or pair up to 4 spare phones over local Wi-Fi QR (`PhonePad`).

[![Release v0.3.0](https://img.shields.io/badge/Release-v0.3.0-d95d24?style=flat-square)](https://github.com/SanTiwari07/RetroVault/releases/tag/v0.3.0)
[![Verify CI](https://github.com/SanTiwari07/RetroVault/actions/workflows/verify.yml/badge.svg)](https://github.com/SanTiwari07/RetroVault/actions/workflows/verify.yml)
[![License](https://img.shields.io/badge/License-MIT%20%2B%20GPL--3.0-3c3732?style=flat-square)](THIRD_PARTY_NOTICES.md)
[![Android](https://img.shields.io/badge/Android-6.0%2B%20(API%2023%2B)-2d6a4f?style=flat-square)](docs/COMPATIBILITY_MATRIX.md)
[![Consoles](https://img.shields.io/badge/Native%20Consoles-10-48423c?style=flat-square)](#supported-consoles--cores)

[Download v0.3.0](https://github.com/SanTiwari07/RetroVault/releases/tag/v0.3.0) · [Quick Start](#quick-start) · [Controls](#controls) · [Benchmarks](#verified-hardware-benchmarks) · [Contribute](CONTRIBUTING.md) · [Docs](docs/USER_GUIDE.md)

<br>

![RetroVault Native Console Showcase on Android 13](assets/demo.gif)

</div>

---

## Why RetroVault?

Most emulator setups require root, complex external frontends, manual core configuration, or questionable ROM packs. RetroVault ships as a self-contained console experience designed around four principles:

1. **Zero-Setup & Zero Root:** Embeds patched `LibretroDroid` (`v0.13.2`) plus 7 SHA-256 pinned native cores directly inside the app alongside a Windows USB bridge (`scrcpy 5.0.1` + `JSNES` fallback).
2. **250 Verified Open-Licensed Games + 100% Authentic Art:** Every starter cartridge carries SHA-256 verification, developer attribution, and explicit license evidence (`MIT`, `GPL`, `LGPL`, `CC0`, `CC-BY`, `Zlib`, `WTFPL`). Artwork (`250 / 250`) comes strictly from official developer art or real framebuffer `PixelCopy` captures (`0` AI thumbnails, `0` duplicates).
3. **Childhood Classics Without Piracy:** Ships a 150-entry reference index (`Mario Universe`, `Contra Collection`, `Childhood 999-in-1`) that **never bundles or downloads commercial ROMs**, while automatically recognizing and categorizing legal user imports via Android SAF or `ImportGames.bat`.
4. **Play Anywhere, Solo or Co-Op:** Use the translucent on-screen touch controller handheld, pair 1-4 spare smartphones wirelessly via **`PhonePad`** QR + 6-digit PIN, or connect to Windows for fullscreen monitor mirroring.

---

## Screenshots (Real Xiaomi `M2101K6I`, Android 13)

<table>
  <tr>
    <td width="50%">
      <img src="screenshots/phone-home.png" alt="RetroVault Console Home and Curated Collections" /><br>
      <sub><b>Console Home & Hubs:</b> Continue Playing hero, Curated Collections, and 10 console filters.</sub>
    </td>
    <td width="50%">
      <img src="screenshots/phone-touchpad-nes.png" alt="RetroVault Translucent On-Screen Touch Controller" /><br>
      <sub><b>On-Screen Touch Controller:</b> D-Pad, SELECT/MENU/START, B/A (plus X/Y/L/R on 16/32-bit systems) with 75 ms frame latch.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="screenshots/phone-gameplay-ps1.png" alt="PlayStation 1 Gameplay on RetroVault" /><br>
      <sub><b>PlayStation 1 & In-Game HUD:</b> Native <code>pcsx_rearmed</code> gameplay with F5/F8 quick states and memory card saves.</sub>
    </td>
    <td width="50%">
      <img src="screenshots/phone-phonepad.png" alt="PhonePad 4-Player QR Wireless Controller Screen" /><br>
      <sub><b>PhonePad Wireless Multiplayer:</b> Scan QR on any phone browser to join as Player 1-4 with Kick controls and live latency telemetry.</sub>
    </td>
  </tr>
</table>

---

## Editions (`Core` vs `Complete`)

Pick the APK that fits your setup on the [v0.3.0 Releases Page](https://github.com/SanTiwari07/RetroVault/releases/tag/v0.3.0):

| Edition | Download Size | Bundled Content | Best For |
|---|---|---|---|
| **`RetroVault-v0.3.0-Core-arm64-release.apk`** | **6.60 MiB** (`6,916,960 B`) | 9 starter cartridges + full 10-console engine + 150-title Franchise/999-in-1 index (`arm64-v8a`, R8) | Users bringing their own legal ROM library on modern phones |
| **`RetroVault-v0.3.0-Complete-release.apk`** | **99.11 MiB** (`103,921,986 B`) | All **250 verified games** across 10 consoles + WebP artwork + 150 reference entries (`arm64-v8a` & `armeabi-v7a`, R8) | Standalone offline plug-and-play console out of the box |
| **`RetroVault-v0.3.0-Windows.zip`** | Source bundle + `SHA256SUMS.txt` | `Setup.bat`, `Play.bat`, `ImportGames.bat`, `Backup.bat`, `Restore.bat`, `GameDoctor.bat` | Mirroring Android to a Windows monitor over USB |

---

## Supported Consoles & Cores

| Platform | Libretro Core | Bundled Open Games | Verified Imports & Saves |
|---|---|---|---|
| **NES** | `fceumm` | 37 | `.nes` (`state-v1`, `.sav`) |
| **Game Boy** | `mgba` | 41 | `.gb` (`state-v1`, `battery.sav`) |
| **Game Boy Color** | `mgba` | 33 | `.gbc` (`state-v1`, `battery.sav`) |
| **Game Boy Advance** | `mgba` | 35 | `.gba` (`state-v1`, `battery.sav`) |
| **CHIP-8 / XO-CHIP** | `jaxe` | 78 (in dedicated collection) | `.ch8` (`state-v1`, `battery.sav`) |
| **Sega Genesis** | `picodrive` | 11 | `.md`, `.gen`, `.bin` (`state-v1`) |
| **Sega Master System** | `picodrive` | 8 | `.sms` (`state-v1`) |
| **Atari 2600** | `stella2014` | 4 | `.a26` (`state-v1`) |
| **SNES** | `snes9x2010` | 2 | `.sfc`, `.smc` (`state-v1`) |
| **PlayStation 1** | `pcsx_rearmed` | 1 | `.pbp`, `.chd`, `.cue` (`state-v1`, `battery.sav`, `pcsx-card2.mcd`) |

---

## Quick Start

### Option A — Android Standalone (Phone / Tablet)
1. Download **`RetroVault-v0.3.0-Complete-release.apk`** (or **`Core-arm64`**) from [Releases](https://github.com/SanTiwari07/RetroVault/releases/tag/v0.3.0) and install on Android 6.0+.
2. Tap any collection (**Childhood 999-in-1**, **Platforming Adventures**, **Run and Gun**, **Tank Battles**, **Arcade Essentials**) and press **Play** (use the on-screen touch controller immediately).
3. *(Optional)* To add legally owned commercial classics (*Super Mario Bros.*, *Contra*, *Battle City*, *Circus Charlie*, *Road Fighter*, etc.), open **Settings -> Import Game Folder (SAF)** and select your ROM folder — RetroVault automatically recognizes aliases and places them into **Mario Universe**, **Contra Collection**, and **Childhood 999-in-1**.

### Option B — Windows USB Monitor Mode
1. Extract **`RetroVault-v0.3.0-Windows.zip`** (or clone this repo), connect an unlocked Android phone with **USB debugging** enabled, and double-click **`Setup.bat`** (`python scripts/console.py setup`).
2. Double-click **`Play.bat`** (or your **RetroVault — Play** desktop shortcut) to mirror fullscreen via `scrcpy 5.0.1` (`--stay-awake --keyboard=uhid --no-audio`).
3. Use **`ImportGames.bat`** to index local cartridges or `.zip` archives on PC, **`GameDoctor.bat`** for diagnostics, and **`Backup.bat`** / **`Restore.bat`** (or `.rvpassport` on Android) for portable saves.

### Controls

| Input Method | Mapping |
|---|---|
| **On-Screen Touch Pad** | Translucent `D-Pad`, `SELECT`, `MENU`, `START`, `A`/`B`/`X`/`Y`, `L`/`R` (toggle in **MENU -> Hide Pad** or **Settings**) |
| **Keyboard (`Play.bat` / OTG)** | **Arrows** (or **WASD** toggle) move · **`Z` / `X`** = A / B · **`A` / `S`** = X / Y · **`Q` / `E`** = L / R · **`Enter` / `Shift`** = Start / Select |
| **System Hotkeys** | **`F5`** Quick Save · **`F8`** Quick Load · **`F11`** In-Game HUD · **`Esc`** Exit Game · **`Left Alt + F`** Toggle `scrcpy` fullscreen |
| **`PhonePad` Wireless (1-4P)** | Open **PhonePad** tab -> scan QR on up to 4 phones on the same Wi-Fi/hotspot -> choose NES / SNES / Left-Handed / 16-Key layout |

---

## Verified Hardware Benchmarks

All hardware numbers below were measured directly on a physical **Xiaomi `M2101K6I`** (Redmi Note 10 Pro Max, Android 13, Snapdragon `SM7150`, Adreno 618, 5,569 MiB RAM):

| Verification Check | Measured Result |
|---|---|
| **Full Catalog Boot & Render (`device_audit.py`)** | **250 / 250** games verified (`16.67 ms` median P50, `18.27 ms` median P99, battery `34.3-37.6 °C`) |
| **Artwork Audit (`generate_audits.py`)** | **250 / 250** authentic (`149` developer title art, `81` `PixelCopy` captures, `20` official covers, `0` duplicate PNGs) |
| **60s Frame Calibration (`device_e2e.py --calibrate`)** | **60.11 FPS** (`3599` samples, `P50 16.64 ms`, `P95 16.82 ms`, `P99 17.36 ms`, grade **`Excellent`**) |
| **Sustained 8-Min Gameplay Soak (`soak_test.py`)** | `498.1 s` across NES -> SNES -> Genesis -> PlayStation 1: **`0` crashes**, max `35.3 °C` (`Thermal Status: 0`), max `148.9 MiB` PSS |
| **`PhonePad` 4-Player Stress & Security** | **4 concurrent WebSocket clients**: **`4.43-6.42 ms`** avg RTT, `0.74 ms` jitter; `409` slot cap, `1008` invalid close, `429` PIN lockout verified |
| **Signed R8 Builds & Offline Mode** | `Core-arm64`: **`424 ms`** cold start / `60.3 MiB` idle PSS; `Complete`: **`482 ms`** cold start / `64.8 MiB` PSS; save preserved across upgrade & Wi-Fi/data off |
| **Desktop & Packaging CI** | `tests/test_vault.py` (`11/11`), `tests/browser_review.py` (`PASS`), `windows.ps1` AST (`0` errors), reproducible ZIP checksum verified |

> **Honest Hardware Notes:** On `M2101K6I`, MIUI Android 13 restricts USB `scrcpy` audio capture (`--no-audio` is default; audio plays cleanly on phone speakers, 3.5mm jack, or Bluetooth) and the USB-C port lacks DisplayPort Alt Mode (`displays=1`). Physical Bluetooth/OTG gamepads and multi-phone physical hardware beyond WebSocket concurrency tests remain untested. See [COMPATIBILITY_MATRIX.md](docs/COMPATIBILITY_MATRIX.md) & [TEST_REPORT.md](docs/TEST_REPORT.md).

---

## Repository Structure

```text
RetroVault/
├── android/          # Native Android GPL-3.0 console app (Shelf, GameActivity, PhonePad, Storage, FTS4, R8)
├── library/          # 250-game catalog, 150 franchise/999-in-1 index, artwork provenances, core pins
├── scripts/          # Host CLI (console.py, vault.py), catalog/artwork curators, APK stager, audit generator
├── tests/            # Unit tests (test_vault.py), Chrome UI test (browser_review.py), Android E2E & soak suite
├── packaging/        # Reproducible source-only Windows ZIP builder (build.py)
├── development/      # Generated CSV audits (GAME_LIBRARY_AUDIT.csv, ARTWORK_AUDIT.csv) & status trackers
├── docs/             # Test Report, Architecture, Compatibility Matrix, Legal Sourcing, Installation, User Guide
├── screenshots/      # Real Redmi M2101K6I & desktop captures
└── *.bat             # Double-click Windows shortcuts (Setup, Play, ImportGames, GameDoctor, Backup, Restore)
```

---

## Contributing & Licensing

Contributors are welcome across **6 accepted tracks** (open-licensed games, franchise reference aliases, official developer artwork, Libretro core/device profiles, UI/PhonePad presets, and host tests). Read **[CONTRIBUTING.md](CONTRIBUTING.md)** for schemas, license rules, and local test commands.

- **Windows host scripts, packaging, tests & Chrome fallback:** [MIT License](LICENSE)
- **Native Android host (`android/` & APK releases):** GNU GPL-3.0 ([android/LICENSE](android/LICENSE)) due to linking `LibretroDroid` and Libretro cores. Full upstream notices live in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and security policies in [SECURITY.md](SECURITY.md).
