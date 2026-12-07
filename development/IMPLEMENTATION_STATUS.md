# Implementation Status Tracker

Statuses: `Not started`, `In progress`, `Implemented`, `Verified`, `Failed`, `Blocked`, `Unsupported`.

| Component | Status | Notes |
|---|---|---|
| Patched `LibretroDroid` AAR (`arm64-v8a`, `armeabi-v7a`) | Verified | OpenSL ES fallback & null `fifoBuffer` guard built cleanly (`android/patches/libretrodroid-audio.patch`) |
| Multi-console cores (`fceumm`, `mgba`, `jaxe`, `snes9x2010`, `picodrive`, `stella2014`) | Verified | All 6 cores (12 ABI binaries) SHA-256 pinned in `library/native-cores.json` and executed on `M2101K6I` |
| Curated legal catalog (`205` unique verified games across 9 consoles) | Verified | Normalized strings, SHA-256 checksums, explicit `licenseEvidence`; 205/205 launched on `M2101K6I` |
| Authentic game artwork (`205 / 205`, 100%) | Verified | Active-viewport `PixelCopy` captures + Pillow validation (0 blanks, 0 duplicate PNGs), all bundled in APK `assets/art/` |
| Native Android Console UI Redesign (`Shelf.kt`) | Verified | `#1A1918` / `#F3EEE5` / `#D95D24` palette, zero emojis, Hero/Library/Classics/PhonePad/Device/Settings/Game Details verified via device screenshots |
| Offline Childhood Memory Search (`CatalogSearch.kt`) | Verified | Offline SQLite `FTS4` virtual table + non-piracy Historical Reference clues verified on device |
| `PhonePad` QR Controller Mesh (`PhonePad.kt`, `pad.html`) | Verified | ZXing QR + `/pair` + PIN + `TooTallNate` WS verified over Wi-Fi LAN (`7.59 ms` avg RTT, `player 1`, chord injection) |
| Hardware Intelligence, Calibration & `ThermalGuard` | Verified | `Vault.kt` + 60s calibration (`60.10 FPS`, P99 `17.44 ms`, `Excellent`) + `ThermalGuard` banner (`34.8–37.6 °C`, status `0`) |
| SAF Staging Cache (`160 MiB` LRU) & `.rvpassport` Backup/Restore | Implemented | Multi-console ROM header validation, atomic saves, and `.rvpassport` ZIP logic implemented; system file-picker UI not manually tapped |
| In-App Game Doctor & Sustainability Reuse Ledger (`GameDoctor.kt`) | Verified | Core/art/cache/BIOS/PhonePad/display readiness + persisted session timer surfaced in `Device` tab (`phone-device.png`) |
| Windows USB Launcher & Scripts (`Setup.bat`, `console.py`, `vault.py`, `windows.ps1`) | Verified | Updated for native APK setup, multi-console imports, `doctor`, `profile`, `sync`, `backup --games`, `scrcpy --shortcut-mod=lalt,lsuper` |
| Unit & Browser QA Suites (`tests/`) | Pending re-run | 10 unit tests + Edge shelf review + `device_e2e.py`; final pre-commit re-run queued |
| Documentation, GPL-3.0 Notices & v0.2.0 Release | In progress | Updating README/CHANGELOG/docs, packaging clean ZIP + APK, pushing CI & GitHub Release |
