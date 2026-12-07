# RetroVault Continuation Audit (December 7, 2026)

This audit documents the verified baseline state of `C:\Projects\02_Hackathons_and_Flagship_Apps\RetroVault` upon resuming work on December 7, 2026.

## 1. Completed and Verified (Prior Baseline)
- **Windows-to-Android USB Console (v0.1.0, commit `bba0e9f`):** `Setup.bat`, `Play.bat`, `ImportGames.bat`, `Backup.bat`, `Restore.bat`, `Settings.bat`, `GameDoctor.bat`, `Uninstall.bat`, `Update.bat` (`scripts/console.py`, `scripts/vault.py`, `scripts/windows.ps1`).
- **Automated Desktop Tests:** `tests/test_vault.py` (9 unit tests passing) and `tests/browser_review.py` (Edge/Playwright shelf QA passing).
- **Patched `LibretroDroid` Native Host (`android/patches/libretrodroid-audio.patch`):** Built `android/build/vault/libretrodroid.aar` (`arm64-v8a` + `armeabi-v7a`) with OpenSL ES fallback and null `fifoBuffer` guard; verified `RetroVault-debug.apk` installs and launches on connected Redmi Note 10 Pro Max (`M2101K6I`, Android 13).
- **89 Real-Device Game Audits (`local/native-results/*.json`):** All 89 audited NES/GB/GBC/GBA/CHIP-8 titles rendered >200 frames (`~60 FPS`, `P99` ~17.8–20.8 ms) and produced valid `PixelCopy` PNG framebuffer captures on `M2101K6I`.

## 2. Implemented but Unverified
- **`PhonePad` QR Controller Mesh (`PhonePad.kt`, `pad.html`):** Embedded `NanoHTTPD` + `Java-WebSocket` server, 6-digit PIN, 4 player slots, layout switcher, `navigator.vibrate(8)`, and RTT ping/pong implemented; **not yet verified end-to-end with a live WebSocket client against the Redmi host**.
- **`Storage.kt` SAF Staging Cache & `Passport.kt` `.rvpassport`:** Implemented for `.nes`/`.gb`/`.gbc`/`.gba`/`.ch8`; **not yet verified with live SAF import/export/restore on `M2101K6I`**.
- **60s Calibration Micro-Benchmark & `ThermalGuard` (`GameActivity.kt`, `Vault.kt`):** Frame-time recording and `getThermalHeadroom()` / `42°C` shader fallback implemented; **not yet verified with interactive calibration run on device**.
- **`sync_native_imports` (`scripts/console.py`):** Implemented to push desktop `.nes` imports to `/sdcard/Android/data/org.retrovault.console/files/desktop`; **pending multi-console expansion and device test**.

## 3. Partially Implemented
- **Curated Legal Game Catalog (`library/native-catalog.json`):** Contains `139` entries (`NES: 2, GameBoy: 26, GameBoyColor: 29, GameBoyAdvance: 13, CHIP-8: 69`), short of the **200+ preferred target** and missing SNES, Sega Genesis, and Atari 2600 cores/games. Only 89 of 139 have been audited on device (`50` CHIP-8 entries unaudited).
- **Authentic Artwork Coverage (`library/artwork-sources.json`):** `RPS` missing from `artwork_manifest.json`; fresh APK installs do not yet bundle verified captured title-screen artwork in `assets/art/` so fresh installs lack thumbnails until each game is launched.
- **Native Android Dashboard (`Shelf.kt`):** Functional raw `GridView` prototype, but lacks console-grade dark-charcoal/warm-off-white/orange design, Continue Playing hero, Game Details view, dedicated PhonePad/Device Center/Game Doctor screens, Sustainability Ledger, and FTS5 childhood memory search.

## 4. Broken
- **`library/native-catalog.json` Schema Inconsistency:** 4 entries (`Pocket Dragster`, `Waternet`, `GBAtris`, `xniq`) store `developer` as `dict`/`list` instead of normalized strings, which caused `TypeError` in the previous session's script and degrades UI display.
- **Stale Project Documentation (`README.md`, `docs/*`):** Still describes the superseded JSNES-in-Chrome prototype and claims native APK installation was rejected on Xiaomi.

## 5. Not Implemented
- SNES (`snes9x2010`), Sega Genesis (`picodrive`), and Atari 2600 (`stella2014`) cores and verified homebrew catalog.
- Offline Childhood Memory Search (`SQLite FTS5` + gameplay-mechanic metadata).
- In-app Game Doctor diagnostics & Sustainability Ledger UI.
- Real-device screenshots of the redesigned native console UI (`screenshots/`).
- `development/` tracking suite & v0.2.0 GitHub release packaging.

## 6. Requires Architectural Attention
- **GPL-3.0 Compliance:** `android/` embeds `LibretroDroid` (GPL-3.0) and Libretro cores (`GPL-2.0`/`GPL-3.0`/`MPL-2.0`). `LICENSE` and `THIRD_PARTY_NOTICES.md` must explicitly reflect GPL-3.0 terms for the combined Android distribution alongside MIT on standalone host scripts.
- **`scrcpy` Shortcut Conflict Mitigation:** Ensure `Alt+F4`, `Escape`, `F5`, `F8`, and `F11` work predictably without `scrcpy` consuming modifier chords or fullscreen exits unintentionally.

## 7. Requires Physical Hardware or User Authorization
- **Audio Capture on `M2101K6I`:** Android 13 / MIUI on this handset rejects `scrcpy` internal audio capture (`AudioRecord` / playback capture disabled); phone speaker output remains the honest default.
- **Native DisplayPort Alt Mode:** Hardware-absent on `M2101K6I` (confirmed via `dumpsys display` and feature flags); USB `scrcpy` bridge to Windows monitor is the primary external-display path.
- **Physical Second Phone / USB Install Prompts:** MIUI "Install via USB" prompts require physical tap if security dialogs appear; desktop WebSocket client tests validate `PhonePad` transport cleanly while true 2nd-phone testing depends on second handset availability.
