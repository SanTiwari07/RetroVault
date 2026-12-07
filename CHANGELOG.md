# Changelog

## 0.3.0

- **10-Console Native Emulation (`+PlayStation 1`):** Evaluated `pcsx_rearmed`, `melonds`, and `mupen64plus_next_gles3` directly on Xiaomi `M2101K6I`; added SHA-256 pinned `pcsx_rearmed` (`arm64-v8a` & `armeabi-v7a`) and excluded DS/N64 cleanly where BIOS/GLES3 requirements broke rendering.
- **250 Verified Open-Licensed Games + 150-Entry Franchise & `999-in-1` Catalog:** Curated +45 open-licensed NES, GBA, Sega Genesis, Sega Master System, Atari 2600, SNES, and PlayStation 1 titles (strictly audited against non-commercial/freeware leaks) and added `library/franchise-catalog.json` so legally user-supplied classics (*Mario*, *Contra*, *Battle City*, *Circus Charlie*, *Road Fighter*, etc.) auto-recognize and organize without bundling commercial ROMs.
- **Collection Hubs & `999-in-1` Classics Console UX (`Shelf.kt`):** Separated `CHIP-8 Collection` from `Home`, added Curated Collection filters (`Mario Universe`, `Contra Collection`, `Childhood 999-in-1`, `Tank Battles`, `Racing Legends`, `Run and Gun`, `Arcade Essentials`, `Platforming Adventures`, `Puzzle Classics`, `Multiplayer Essentials`, `Hidden Gems`, `Homebrew Showcase`), focusable D-pad/keyboard controls, WebP + `LruCache` thumbnails, `FTS4` v2 search indexing, and separated playable vs awaiting-import vs unsupported stats in `GameDoctor`.
- **Authentic Official & Developer Artwork Provenance (`curate_artwork.py`):** Classified all `250/250` artworks (`149` developer title art, `81` `PixelCopy` captures, `20` official covers; `0` duplicates) with WebP bundling and license/credit tracking in `development/ARTWORK_AUDIT.csv`.
- **`PhonePad` Hardening (`PhonePad.kt`, `pad.html`):** Added per-IP PIN brute-force rate limiting (`429`), active player roster + Kick UI, 4 controller layouts, and sequenced `ping:<seq>` latency + jitter telemetry (`6.42 ms` avg RTT across 4 concurrent WebSocket clients).
- **On-Screen Touch Controller (`GameActivity.kt`, `Shelf.kt`):** Added translucent multi-touch controls (`D-Pad`, `SELECT`, `MENU`, `START`, `A/B/X/Y`, `L/R`) with 75 ms frame-safe input hold and Settings/HUD toggle so all games play directly by touch without requiring an external keyboard.
- **Signed Release Flavors & R8 Optimization (`android/build.gradle`, `proguard-rules.pro`):** Added R8 minification, resource shrinking, and `Core` (`6,822,803 B`, `arm64-v8a`) vs `Complete` (`103,827,780 B`, 250 games) signed release builds, plus contributor onboarding (`CONTRIBUTING.md`), 8-minute soak testing (`0` crashes, `<=35.3 °C`, `148.9 MiB` max PSS), and `assets/demo.gif`.

## 0.2.0

- Embedded patched `LibretroDroid` across 9 consoles (`fceumm`, `mgba`, `jaxe`, `snes9x2010`, `picodrive`, `stella2014`), expanded catalog to 205 games with 100% captured artwork, added `#1A1918` console dashboard, offline `FTS4` search, `PhonePad`, `ThermalGuard`, `GameDoctor`, `.rvpassport`, and SAF cache.

## 0.1.0 development preview

- Added Windows-to-Android USB gaming workflow, legal two-game NES starter catalog, checksum imports, versioned state copies, safe recovery, and browser test suite.
