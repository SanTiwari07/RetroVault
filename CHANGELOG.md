# Changelog

## 0.2.0

- **Native 9-Console Android Host:** Embedded patched `LibretroDroid` (`arm64-v8a` & `armeabi-v7a`) with SHA-256 pinned `fceumm`, `snes9x2010`, `picodrive`, `stella2014`, `mgba`, and `jaxe` cores alongside the preserved Windows/Chrome `JSNES` fallback.
- **205 Verified Open-Licensed Games:** Expanded `library/native-catalog.json` to `205` unique launch-verified titles across NES (14), SNES (1), Sega Genesis (6), Sega Master System (2), Atari 2600 (3), Game Boy (41), Game Boy Color (33), Game Boy Advance (27), and CHIP-8/XO-CHIP (78) with explicit `licenseEvidence`, normalized string metadata, and `205/205` authentic title/gameplay screenshots bundled in `assets/art/`.
- **Console UI Redesign & Offline FTS4 Search:** Added the `#1A1918` / `#F3EEE5` / `#D95D24` Android dashboard (`Home`, `Library`, `Classics`, `PhonePad`, `Device`, `Settings`), offline SQLite `FTS4` Childhood Memory Search, `GameDetails`, `GameDoctor`, `ThermalGuard`, and touch/hotkey (`F11`) gameplay HUD.
- **`PhonePad` Local Wi-Fi Controllers & Recovery:** Added ZXing QR + 6-digit PIN pairing, 4-player WebSocket routing, `.rvpassport` export/restore, SAF 160 MiB LRU staging cache, and native Windows `doctor`/`profile`/`sync`/`backup` integration.
- **Real-Device Verification (`M2101K6I`, Android 13):** Verified all `205/205` launches (`16.69 ms` median P50), 60-second `Excellent` calibration (`60.10 FPS`), live Wi-Fi `PhonePad` RTT (`7.59 ms` avg), and end-to-end save/restore across all 9 consoles.

## 0.1.0 development preview

- Added a Windows-to-Android USB gaming workflow, legal two-game NES starter catalog and checksum-based imports.
- Added versioned state copies, safe recovery and an isolated desktop browser test.
- Replaced the original list dashboard with a cartridge shelf, original illustrated sleeves, game provenance, quick resume and compact classic browsing.
- Adopted the owner's controller artwork for the banner, dashboard mark and desktop shortcuts.
