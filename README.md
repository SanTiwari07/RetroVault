<div align="center">

![RetroVault — Reconnect. Replay. Relive.](assets/banner.svg)

# RetroVault

**Turn a spare Android phone into an offline, zero-root, 10-console retro gaming station.**

Play handheld with the built-in multi-touch controller, mirror to your Windows monitor over USB (`scrcpy`), or scan a QR code on up to 4 spare phones to play local wireless co-op (`PhonePad`).

[![Release v0.3.0](https://img.shields.io/badge/Release-v0.3.0-d95d24?style=flat-square)](https://github.com/SanTiwari07/RetroVault/releases/tag/v0.3.0)
[![Verify CI](https://github.com/SanTiwari07/RetroVault/actions/workflows/verify.yml/badge.svg)](https://github.com/SanTiwari07/RetroVault/actions/workflows/verify.yml)
[![License](https://img.shields.io/badge/License-MIT%20%2B%20GPL--3.0-3c3732?style=flat-square)](THIRD_PARTY_NOTICES.md)
[![Android](https://img.shields.io/badge/Android-6.0%2B%20(API%2023%2B)-2d6a4f?style=flat-square)](docs/COMPATIBILITY_MATRIX.md)
[![Consoles](https://img.shields.io/badge/Consoles-10%20Native-48423c?style=flat-square)](#supported-consoles--cores)
[![Author](https://img.shields.io/badge/Author-%40SanTiwari07-1a1918?style=flat-square)](#about-the-author)

<br>

**Topics:** `retro-gaming` · `android` · `emulator` · `libretro` · `libretrodroid` · `scrcpy` · `nes` · `playstation` · `multiplayer` · `gamepad` · `offline-first` · `kotlin` · `python` · `open-source`

<br>

[Download v0.3.0](https://github.com/SanTiwari07/RetroVault/releases/tag/v0.3.0) · [Interactive Setup](#choose-your-setup-path) · [Setup with AI](#set-up-in-60-seconds-with-ai-claude-antigravity-cursor-codex) · [Benchmarks](#verified-hardware-benchmarks) · [About the Author](#about-the-author) · [Contribute](CONTRIBUTING.md)

<br>

![RetroVault Native Console Showcase on Android 13](assets/demo.gif)

</div>

---

## See It Running on Real Hardware

<table>
  <tr>
    <td width="50%">
      <img src="screenshots/phone-home.png" alt="RetroVault Console Home and Curated Collections" /><br>
      <sub><b>Console Home & Curated Hubs:</b> Continue Playing hero, <code>Mario Universe</code>, <code>Contra Collection</code>, <code>Childhood 999-in-1</code>, and 10 console filters.</sub>
    </td>
    <td width="50%">
      <img src="screenshots/phone-touchpad-nes.png" alt="RetroVault Translucent On-Screen Touch Controller" /><br>
      <sub><b>Translucent Touch Gamepad:</b> Multi-touch D-Pad, SELECT/MENU/START, B/A (plus X/Y/L/R on 16/32-bit consoles) with a 75 ms frame hold latch.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="screenshots/phone-gameplay-ps1.png" alt="PlayStation 1 Gameplay on RetroVault" /><br>
      <sub><b>Native PlayStation 1 + In-Game HUD:</b> 60 FPS <code>pcsx_rearmed</code> gameplay with F5/F8 quick save states and memory cards.</sub>
    </td>
    <td width="50%">
      <img src="screenshots/phone-phonepad.png" alt="PhonePad 4-Player QR Wireless Controller Screen" /><br>
      <sub><b>PhonePad Wireless Co-Op:</b> Scan QR in any mobile browser to connect Player 1-4 (~4.5 ms Wi-Fi RTT) with live latency pills and Kick controls.</sub>
    </td>
  </tr>
</table>

---

## Choose Your Setup Path

Click any path below to expand step-by-step instructions:

<details open>
<summary><b>Path 1 — Standalone Android Phone (No PC Required, 1 Minute)</b></summary>

1. Download either APK from **[RetroVault v0.3.0 Releases](https://github.com/SanTiwari07/RetroVault/releases/tag/v0.3.0)**:
   - **`RetroVault-v0.3.0-Core-arm64-release.apk` (`6.60 MiB`):** Ultra-light R8 `arm64-v8a` build with 9 starter cartridges + full 10-console engine (best if importing your own ROM folder).
   - **`RetroVault-v0.3.0-Complete-release.apk` (`99.11 MiB`):** All **250 verified open-licensed games** across 10 consoles with WebP artwork + 150 franchise/999-in-1 reference entries bundled offline.
2. Install on any **Android 6.0+** phone, open any collection, and tap **Play** — use the built-in multi-touch controls right away.

</details>

<details>
<summary><b>Path 2 — Play on a Windows Monitor over USB (Keyboard & Mouse)</b></summary>

1. Download **`RetroVault-v0.3.0-Windows.zip`** (or clone this repository) and connect an unlocked Android phone with **Developer options -> USB debugging** enabled.
2. Double-click **`Setup.bat`** (`python scripts/console.py setup`). It downloads SHA-256 pinned `scrcpy 5.0.1` + ADB, builds `RetroVault-Library/`, creates desktop shortcuts, and installs/syncs RetroVault.
3. Double-click **`Play.bat`** (or **RetroVault — Play** on your desktop) to open RetroVault on your monitor (`--stay-awake --keyboard=uhid --no-audio`).
4. **Controls:** Arrows (or WASD toggle) move · `Z`/`X` = A/B · `A`/`S` = X/Y · `Q`/`E` = L/R · `Enter`/`Shift` = Start/Select · `F5`/`F8` = Quick Save/Load · `F11` = HUD · `Left Alt + F` = Toggle fullscreen.

</details>

<details>
<summary><b>Path 3 — 4-Player Wireless Controllers Without Buying Gamepads (PhonePad)</b></summary>

1. Connect the host Android phone and up to **4 spare phones** to the same Wi-Fi network (or enable a mobile hotspot on one phone).
2. Open the **PhonePad** tab in RetroVault.
3. Scan the displayed QR code with each spare phone's camera (opens zero-install mobile web controller in Safari/Chrome) and enter the 6-digit pairing PIN.
4. Choose **NES / Arcade**, **SNES / GBA (L/R)**, **Left-Handed**, or **Full 16-Key** layout and play together with real-time RTT latency feedback and **Kick** roster management on host.

</details>

<details>
<summary><b>Path 4 — Load Your Legal Mario, Contra, 999-in-1 & PS1 Cartridges</b></summary>

RetroVault **never downloads or bundles unauthorized commercial ROMs**, while making your own legal backups effortless to organize:
- **On Android:** Open **Settings -> Import Game Folder (SAF)** (or tap any `AWAITING LEGAL IMPORT` card inside **Mario Universe** / **Contra Collection** / **Childhood 999-in-1**) and grant folder access.
- **From Windows:** Drop `.nes`, `.sfc`, `.smc`, `.md`, `.gen`, `.bin`, `.sms`, `.a26`, `.gb`, `.gbc`, `.gba`, `.ch8`, `.pbp`, `.chd`, `.cue`, or single-ROM `.zip` files into `RetroVault-Library\Imports\` and run **`ImportGames.bat`**.
- **Auto-Organization:** Filenames such as `Super Mario Bros (USA).nes`, `Contra.nes`, or `Battle City.nes` automatically match RetroVault's 150-title franchise catalog and populate collections with genre/multiplayer metadata.

</details>

---

## Set Up in 60 Seconds with AI (Claude, Antigravity, Cursor, Codex)

Want an AI coding agent to verify your environment, install the right APK onto your connected Android phone, configure monitor mode, and run hardware diagnostics automatically?

<details open>
<summary><b>Copy & Paste This Setup Prompt Into Your AI Assistant</b></summary>

```text
Set up RetroVault from https://github.com/SanTiwari07/RetroVault in this workspace on my machine:
1. Check Python, Git, and any connected Android phone over ADB (runtime/scrcpy-win64-v5.0.1/adb.exe devices -l or system adb). If USB debugging or MIUI "Install via USB" needs confirmation, pause and guide me clearly.
2. Ask me whether I want:
   - Core edition (RetroVault-v0.3.0-Core-arm64-release.apk, ~6.6 MiB, 9 starter games, ideal for BYO ROMs), or
   - Complete edition (RetroVault-v0.3.0-Complete-release.apk, ~99.1 MiB, all 250 open-licensed games across 10 consoles).
3. Download or stage the chosen v0.3.0 release APK (and verify SHA-256 against the release .sha256 file), or run Setup.bat / `python scripts/console.py setup`.
4. Run `python -m unittest discover -s tests -v` and `python scripts/console.py doctor` to verify all cores, storage, and hardware telemetry.
5. If I have a folder of my own legally owned ROMs (.nes/.sfc/.gb/.gba/.md/.sms/.a26/.pbp/.chd/.ch8), import them safely via `python scripts/console.py import "<folder>"` without ever downloading external commercial ROMs.
6. Give me exact steps to launch handheld (touch controls) or on my Windows monitor via Play.bat.
```

</details>

---

## Architecture at a Glance

```mermaid
flowchart LR
    P["Android Host (org.retrovault.console)\nLibretroDroid + 7 Cores + Touch Pad"] -->|USB Video + UHID Keys| W["Windows Monitor Bridge\nPlay.bat + scrcpy 5.0.1 + JSNES fallback"]
    P <-->|LAN / Hotspot QR + PIN + WebSocket| M1["Player 1-4 Spare Phones\nPhonePad Browser Gamepad (pad.html)"]
    P --> S["160 MiB SAF LRU Staging Cache\nSHA-256 Verified + FTS4 Search"]
    W --> B["RetroVault-Library\nImports, Covers, Backups (.zip/.rvpassport)"]
```

---

## Supported Consoles & Hardware Benchmarks

<details>
<summary><b>10 Supported Consoles & Libretro Cores (250 Verified Starter Games)</b></summary>

| Platform | Libretro Core | Starter Games | Verified Containers & Saves |
|---|---|---|---|
| **NES** | `fceumm` | 37 | `.nes` (`state-v1`, `.sav`) |
| **Game Boy** | `mgba` | 41 | `.gb` (`state-v1`, `battery.sav`) |
| **Game Boy Color** | `mgba` | 33 | `.gbc` (`state-v1`, `battery.sav`) |
| **Game Boy Advance** | `mgba` | 35 | `.gba` (`state-v1`, `battery.sav`) |
| **CHIP-8 / XO-CHIP** | `jaxe` | 78 *(separate collection)* | `.ch8` (`state-v1`, `battery.sav`) |
| **Sega Genesis** | `picodrive` | 11 | `.md`, `.gen`, `.bin` (`state-v1`) |
| **Sega Master System** | `picodrive` | 8 | `.sms` (`state-v1`) |
| **Atari 2600** | `stella2014` | 4 | `.a26` (`state-v1`) |
| **SNES** | `snes9x2010` | 2 | `.sfc`, `.smc` (`state-v1`) |
| **PlayStation 1** | `pcsx_rearmed` | 1 | `.pbp`, `.chd`, `.cue` (`state-v1`, `battery.sav`, `pcsx-card2.mcd`) |

</details>

<details open>
<summary><b>Real-Device Verification Summary — Xiaomi M2101K6I (Android 13, SM7150 / Adreno 618)</b></summary>

| Verification Check | Measured Result |
|---|---|
| **Full Catalog Boot & Render (`device_audit.py`)** | **250 / 250** games verified (`16.67 ms` median P50, `18.27 ms` median P99, battery `34.3-37.6 °C`) |
| **Artwork Audit (`generate_audits.py`)** | **250 / 250** authentic (`149` developer title art, `81` `PixelCopy` captures, `20` official covers, `0` duplicates) |
| **60s Frame Calibration (`device_e2e.py --calibrate`)** | **60.11 FPS** (`3599` samples, `P50 16.64 ms`, `P95 16.82 ms`, `P99 17.36 ms`, grade **`Excellent`**) |
| **Sustained 8-Min Gameplay Soak (`soak_test.py`)** | `498.1 s` continuous play (`NES` -> `SNES` -> `Genesis` -> `PS1`): **`0` crashes**, max `35.3 °C`, max `148.9 MiB` PSS |
| **`PhonePad` 4-Player Concurrency & Security** | **4 simultaneous WebSocket clients**: **`4.43-6.42 ms`** avg RTT, `0.74 ms` jitter; `409` slot cap, `1008` invalid close, `429` PIN lockout verified |
| **Signed R8 APKs, Touch Pad & Offline Mode** | `Core-arm64`: **`424 ms`** cold start / `60.3 MiB` PSS; `Complete`: **`482 ms`** cold start / `64.8 MiB` PSS; touch gameplay + upgrade save + Wi-Fi/data off verified |
| **Desktop & Packaging CI** | `tests/test_vault.py` (`11/11`), `tests/browser_review.py` (`PASS`), `windows.ps1` AST (`0` errors), reproducible ZIP checksum |

> **Honest Limitations:** MIUI Android 13 on `M2101K6I` blocks USB `scrcpy` audio forwarding (`--no-audio` is default; audio plays on phone speakers, 3.5mm jack, or Bluetooth) and lacks hardware DisplayPort Alt Mode (`displays=1`). Physical Bluetooth/OTG gamepads and multi-phone physical controller tests remain untested on separate handsets. Full details live in [TEST_REPORT.md](docs/TEST_REPORT.md) and [COMPATIBILITY_MATRIX.md](docs/COMPATIBILITY_MATRIX.md).

</details>

<details>
<summary><b>Repository Structure & Key Docs</b></summary>

```text
RetroVault/
├── android/          # Native Android GPL-3.0 host (Shelf, GameActivity, PhonePad, Storage, FTS4, R8, mipmaps)
├── library/          # 250-game catalog, 150 franchise/999-in-1 index, artwork provenances, core pins
├── scripts/          # Host CLI (console.py, vault.py), catalog/artwork curators, APK stager, audit generator
├── tests/            # Unit tests (test_vault.py), Chrome UI test (browser_review.py), Android E2E & soak suite
├── packaging/        # Reproducible source-only Windows ZIP builder (build.py)
├── development/      # Generated CSV audits (GAME_LIBRARY_AUDIT.csv, ARTWORK_AUDIT.csv) & status trackers
├── docs/             # Test Report, Architecture, Compatibility Matrix, Legal Sourcing, Installation, User Guide
├── screenshots/      # Real Redmi M2101K6I & desktop captures
└── *.bat             # Double-click Windows shortcuts (Setup, Play, ImportGames, GameDoctor, Backup, Restore)
```

[Installation](docs/INSTALLATION.md) · [User Guide](docs/USER_GUIDE.md) · [Test Report](docs/TEST_REPORT.md) · [Architecture](docs/ARCHITECTURE.md) · [Legal Game Sourcing](docs/LEGAL.md) · [Troubleshooting](docs/TROUBLESHOOTING.md)

</details>

---

## About the Author

Built by **Sanskar Tiwari** ([@SanTiwari07](https://github.com/SanTiwari07) · [santiwari07.qzz.io](https://santiwari07.qzz.io/)) in India.

I created RetroVault because I wanted to turn spare Android phones into plug-and-play retro consoles that capture the nostalgia of childhood 999-in-1 cartridges—without shady ROM sites, bloated adware emulators, root access, or expensive accessories.

- **Want to add games, artwork, cores, controller layouts, or device benchmarks?** Check out **[CONTRIBUTING.md](CONTRIBUTING.md)** for all 6 contribution paths and local verification steps.
- **Found this useful?** Star the repo, share your device benchmark in [Community Profiles](docs/COMMUNITY_PROFILES.md), or open an issue/PR!

---

## Licensing & Privacy

- **Windows host scripts, packaging, tests & Chrome fallback:** [MIT License](LICENSE)
- **Native Android host (`android/` & APK releases):** GNU GPL-3.0 ([android/LICENSE](android/LICENSE)) due to linking `LibretroDroid` and Libretro cores. All upstream licenses live in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), and security/privacy guarantees live in [SECURITY.md](SECURITY.md).
