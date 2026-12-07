![RetroVault — Reconnect. Replay. Relive.](assets/banner.svg)

# RetroVault

Turn a spare Android phone into a multi-console retro station you can play handheld or mirrored to a monitor over USB. RetroVault embeds a native Libretro host (`LibretroDroid`) supporting **9 consoles**, ships **205 verified open-licensed starter games** with **100% authentic title-screen artwork**, pairs extra phones over local Wi-Fi QR (`PhonePad`), and connects to Windows for zero-setup staging, backups, and keyboard forwarding.

![RetroVault Native Console Home on Android 13 (Redmi Note 10 Pro Max)](screenshots/phone-home.png)

## Highlights (v0.2.0)

- **Native 9-Console Emulation (`LibretroDroid` + 6 SHA-256 Pinned Cores):** Runs NES (`fceumm`), SNES (`snes9x2010`), Sega Genesis & Master System (`picodrive`), Atari 2600 (`stella2014`), Game Boy / Color / Advance (`mgba`), and CHIP-8 / XO-CHIP (`jaxe`) cleanly inside the app without root or external frontend setup. Preserves the Chrome `JSNES` fallback on Windows.
- **205 Curated, Verified Legal Games:** Every bundled cartridge has SHA-256 verification, normalized metadata, explicit `licenseEvidence`, and real captured title/gameplay art bundled offline inside `assets/art/` (`205 / 205` launch-verified and authentic).
- **`PhonePad` Zero-Install QR Wi-Fi Controllers:** Turns up to 4 spare phones on the same Wi-Fi network or hotspot into low-latency Player 1–4 gamepads via QR scan and 6-digit PIN authentication (measured `7.59 ms` average Wi-Fi WebSocket RTT on `M2101K6I`).
- **Offline Childhood Memory Search (`SQLite FTS4`):** Searches titles, descriptions, genres, and historical platform references offline without external API calls or ROM download links.
- **Hardware Intelligence, Calibration & `ThermalGuard`:** Probes SoC/GPU/RAM/Vulkan/external display count, runs a 60-second 3,600-frame calibration benchmark (`60.10 FPS`, P99 `17.44 ms`, `Excellent` on `M2101K6I`), and steps down shaders automatically at thermal headroom thresholds or `42 °C`.
- **Portable Recovery & Windows Bridge:** Exports `.rvpassport` save archives on Android and maintains versioned Windows `tar` + ZIP backups, SAF 160 MiB LRU staging with ROM magic-byte validation, and `scrcpy` monitor mirroring.

![RetroVault Game Details, Library Search, and Device Center on Android](screenshots/phone-details.png)

## Quick Start

### Android Standalone or With Windows USB

1. Download the Android APK and/or Windows bundle from the [v0.2.0 GitHub Release](https://github.com/SanTiwari07/RetroVault/releases), or clone the repo on 64-bit Windows.
2. **With Windows USB:** Connect an unlocked Android phone with USB debugging enabled, then run **Setup.bat** (`python scripts/console.py setup`). It installs the native Android host (`org.retrovault.console`), syncs desktop-imported ROMs, and verifies connection health.
3. Run **Play.bat** to launch `scrcpy` mirroring with physical keyboard forwarding, **ImportGames.bat** to import legally owned `.nes/.sfc/.smc/.md/.gen/.bin/.sms/.a26/.gb/.gbc/.gba/.ch8` cartridges or `.rvpassport` backups, and **GameDoctor.bat** (`python scripts/console.py doctor`) to inspect cores, artwork, storage, and thermals.

### Controls

- **D-Pad / Move:** Arrow keys (or WASD toggle in Settings)
- **Buttons:** `Z` = A, `X` = B, `A` = X, `S` = Y, `Q` = L1, `E` = R1, `Enter` = Start, `Shift` = Select
- **System Hotkeys:** `F5` quick save, `F8` quick restore, `F11` HUD overlay / fullscreen, `Esc` exit back to shelf
- **Wireless Controllers:** Open the **PhonePad** tab on Android and scan the QR code from another phone on the same Wi-Fi/hotspot (`URL + 6-digit PIN`).

## Verification Summary (Xiaomi `M2101K6I`, Android 13)

| Check | Result | Measured Evidence |
|---|---|---|
| Full Catalog Launch Audit | **205 / 205** verified across 9 consoles | Median P50 `16.69 ms`, median P99 `18.31 ms`, battery `34.8–37.6 °C` |
| Authentic Artwork Audit | **205 / 205** (`100%`), `0` duplicate PNGs | Active-viewport `PixelCopy` captures validated & bundled in APK |
| 60s Calibration Run | **Excellent** (`3599` samples) | `60.10 FPS`, P50 `16.64 ms`, P95 `16.82 ms`, P99 `17.44 ms` |
| `PhonePad` Live Wi-Fi Pairing | **PASS** (`player 1`) | Avg WS RTT `7.59 ms` (min `5.03 ms`, max `16.71 ms`) |
| Multi-Console Gameplay & Save/Load | **9 / 9 consoles PASS** | Input + `F5`/`F8` `state-v1` + `battery.sav` + `F11` HUD verified |
| Automated Desktop & Script Checks | **PASS** | `tests/test_vault.py` (`10/10`), `tests/browser_review.py`, `windows.ps1` AST (`0` errors) |

Full audit tables live in [development/GAME_LIBRARY_AUDIT.csv](development/GAME_LIBRARY_AUDIT.csv), [development/ARTWORK_AUDIT.csv](development/ARTWORK_AUDIT.csv), and [docs/TEST_REPORT.md](docs/TEST_REPORT.md).

## Documentation

[Installation](docs/INSTALLATION.md) · [User guide](docs/USER_GUIDE.md) · [Troubleshooting & recovery](docs/TROUBLESHOOTING.md) · [Test report](docs/TEST_REPORT.md) · [Compatibility matrix](docs/COMPATIBILITY_MATRIX.md)

[Architecture](docs/ARCHITECTURE.md) · [Product direction](docs/PRODUCT.md) · [Dependency evaluation](docs/DEPENDENCY_EVALUATION.md) · [Community profiles](docs/COMMUNITY_PROFILES.md) · [Legal game sourcing](docs/LEGAL.md)

## Contributing & Licensing

- **Desktop tooling & scripts (`scripts/`, `packaging/`, docs):** [MIT License](LICENSE)
- **Native Android host (`android/`):** GNU GPL-3.0 ([`android/LICENSE`](android/LICENSE)) due to embedding `LibretroDroid` (GPL-3.0) and Libretro cores (`GPL-2.0`/`GPL-3.0`/`MPL-2.0`). See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for all upstream attributions and licenses.
- Commercial ROMs, BIOS files, device serials, and personal saves are excluded by design; keep test libraries isolated and review [Contributing](CONTRIBUTING.md) and [Security](SECURITY.md).
