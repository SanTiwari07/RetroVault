![RetroVault — Reconnect. Replay. Relive.](assets/banner.svg)

# RetroVault

Turn a spare Android phone into a multi-console retro station you can play handheld or mirrored to a monitor over USB. RetroVault embeds a native Libretro host (`LibretroDroid`) supporting **10 consoles**, ships **250 verified open-licensed starter games** with **100% authentic artwork**, auto-organizes legally imported childhood classics (*Mario*, *Contra*, *Battle City*, *999-in-1* hubs), pairs up to 4 spare phones over local Wi-Fi QR (`PhonePad`), and connects to Windows for zero-setup backups, artwork sync, and keyboard forwarding.

![RetroVault Native Console Showcase on Android 13](assets/demo.gif)

---

## Highlights (v0.3.0)

- **Native 10-Console Emulation (`LibretroDroid` + 7 SHA-256 Pinned Cores):** Runs PlayStation 1 (`pcsx_rearmed`), NES (`fceumm`), SNES (`snes9x2010`), Sega Genesis & Master System (`picodrive`), Atari 2600 (`stella2014`), Game Boy / Color / Advance (`mgba`), and CHIP-8 / XO-CHIP (`jaxe`) cleanly inside the app without root, while keeping the Windows/Chrome `JSNES` fallback intact.
- **250 Verified Open-Licensed Games + 150-Entry Franchise & `999-in-1` Guide:** Every bundled cartridge carries SHA-256 verification, license evidence, multiplayer count, collections (`Mario Universe`, `Contra Collection`, `Childhood 999-in-1`, `Tank Battles`, `Racing Legends`, `Run and Gun`, `Arcade Essentials`, `Platforming Adventures`, `Puzzle Classics`, `Multiplayer Essentials`, `Hidden Gems`, `Homebrew Showcase`, `CHIP-8 Collection`), and validated WebP/PNG artwork (`250 / 250` authentic, `0` duplicates). Legal commercial ROMs imported via SAF or `ImportGames.bat` automatically match aliases and organize without ever downloading or bundling unauthorized files.
- **Two Signed Release Editions (`Core` vs `Complete`):** Choose lightweight `RetroVault-v0.3.0-Core-arm64-release.apk` (**6.50 MiB**, R8-minified `arm64-v8a` for BYO legal ROM libraries) or standalone `RetroVault-v0.3.0-Complete-release.apk` (**99.02 MiB**, smaller than v0.2.0 even with +45 games and PlayStation 1!).
- **Hardened `PhonePad` 4-Player Wi-Fi Controllers:** Pairs up to 4 spare phones via QR + rate-limited 6-digit PIN (`pad.html` with 4 layouts and live RTT/jitter badge; verified **4 concurrent WebSocket players at `6.42 ms` avg RTT** on `M2101K6I`, plus `Kick` roster controls in-app).
- **Hardware Intelligence, 8-Minute Soak & `ThermalGuard`:** Probes SoC/GPU/RAM/Vulkan/Display count, runs 60-second FPS calibration (**`60.11 FPS`**, `P99 17.36 ms`, `Excellent`), and sustained 8-minute multi-console gameplay soak testing (`0` crashes, max `35.3 °C`, `Thermal Status: 0`, max `148.9 MiB` PSS).

![RetroVault Console Home and Curated Collections](screenshots/phone-home.png)

---

## Repository Layout

| Folder / File | Purpose |
|---|---|
| `android/` | Native Android GPL-3.0 host (`Shelf`, `GameActivity`, `PhonePad`, `Storage`, `Vault`, `CatalogSearch`, `GameDoctor`, `Passport`, R8 ProGuard) |
| `library/` | `native-catalog.json` (250 games), `franchise-catalog.json` (150 ref entries), `artwork-sources.json` (250 provenances), `native-cores.json` (7 cores / 14 binaries), `dependencies.json` |
| `scripts/` | Windows host CLI & build/audit pipeline (`console.py`, `vault.py`, `prepare_native.py`, `curate_catalog.py`, `build_franchise_catalog.py`, `curate_artwork.py`, `device_audit.py`, `generate_audits.py`, `phone_web.py`, `windows.ps1`) |
| `tests/` | Unit tests (`test_vault.py`), Edge browser UI test (`browser_review.py`), Android E2E & 4P PhonePad test (`device_e2e.py`), thermal soak runner (`soak_test.py`) |
| `packaging/` | Reproducible source-only Windows ZIP packer (`build.py` -> `RetroVault-v0.3.0-Windows.zip`) |
| `development/` | Machine-generated audit CSVs (`GAME_LIBRARY_AUDIT.csv`, `ARTWORK_AUDIT.csv`) and milestone trackers |
| `docs/` | Consolidated [Test Report](docs/TEST_REPORT.md), [Architecture](docs/ARCHITECTURE.md), [Compatibility Matrix](docs/COMPATIBILITY_MATRIX.md), [Legal Sourcing](docs/LEGAL.md), [User Guide](docs/USER_GUIDE.md), [Installation](docs/INSTALLATION.md) |
| `*.bat` | Double-click Windows shortcuts (`Setup.bat`, `Play.bat`, `ImportGames.bat`, `GameDoctor.bat`, `Backup.bat`, `Restore.bat`, `Settings.bat`, `Update.bat`, `Uninstall.bat`) |

---

## Verification Summary (Xiaomi `M2101K6I`, Android 13)

| Check | Result | Measured Evidence |
|---|---|---|
| Full Catalog Launch Audit | **250 / 250** across 10 consoles | Median P50 `16.67 ms`, median P99 `18.27 ms`, battery `34.3–37.6 °C` |
| Authentic Artwork Audit | **250 / 250** (`100%`), `0` duplicate PNGs | `149` developer title art, `81` `PixelCopy` captures, `20` official covers |
| 60s Calibration Run | **Excellent** (`3599` samples) | `60.11 FPS`, P50 `16.64 ms`, P95 `16.82 ms`, P99 `17.36 ms`, `35.3 °C` |
| 8-Min Gameplay Soak | **PASS (`0` crashes)** | `498.1 s` across NES/SNES/Genesis/PS1, max `35.3 °C`, max PSS `148.9 MiB` |
| `PhonePad` 4-Player Wi-Fi Mesh | **PASS (4 concurrent slots)** | `6.42 ms` avg RTT (`7.82 ms` P95, `0.74 ms` jitter), `409`/`429`/`1008` checks pass |
| Multi-Console Save & HUD | **10 / 10 consoles PASS** | Input + `F5`/`F8` `state-v1` + `battery.sav` + PS1 `pcsx-card2.mcd` + `F11` HUD |
| Windows Automated Suites | **PASS** | `tests/test_vault.py` (`11/11`), `tests/browser_review.py`, `windows.ps1` AST (`0` errors) |

Full audit CSVs live in [development/GAME_LIBRARY_AUDIT.csv](development/GAME_LIBRARY_AUDIT.csv), [development/ARTWORK_AUDIT.csv](development/ARTWORK_AUDIT.csv), and [docs/TEST_REPORT.md](docs/TEST_REPORT.md).

---

## Documentation & Contributing

- [Installation](docs/INSTALLATION.md) · [User Guide](docs/USER_GUIDE.md) · [Test Report](docs/TEST_REPORT.md) · [Compatibility Matrix](docs/COMPATIBILITY_MATRIX.md) · [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Architecture](docs/ARCHITECTURE.md) · [Legal Game Sourcing](docs/LEGAL.md) · [Dependency Evaluation](docs/DEPENDENCY_EVALUATION.md) · [Community Profiles](docs/COMMUNITY_PROFILES.md) · [Product Direction](docs/PRODUCT.md)
- **Want to contribute games, artwork, cores, layouts, or device benchmarks?** Read [CONTRIBUTING.md](CONTRIBUTING.md) for all six accepted contribution workflows and validation checks.

## Licensing & Privacy

- **Desktop tooling, scripts & fallback (`scripts/`, `frontend/`, `tests/`, `packaging/`):** [MIT License](LICENSE)
- **Native Android host (`android/` & APKs):** GNU GPL-3.0 ([android/LICENSE](android/LICENSE)) due to linking `LibretroDroid` (GPL-3.0) and Libretro cores (`GPL-2.0`/`GPL-3.0`/`MPL-2.0`). See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- Unauthorized commercial ROMs, BIOS dumps, keystore secrets, ADB serials, and personal saves are excluded by design; review [SECURITY.md](SECURITY.md).
